import math

from dsp.time_domain import convolve_signals
from dsp.fourier import fourier_transform

# h(n) = hd(n) * w(n)

FILTER_TYPES = ("Low pass", "High pass", "Band pass", "Band stop")
WINDOWS = (
    ("Rectangular", 21, 0.9),
    ("Hanning", 44, 3.1),
    ("Hamming", 53, 3.3),
    ("Blackman", 74, 5.5),
)

def choose_window(attenuation):
    for name, max_attenuation, constant in WINDOWS:
        if attenuation <= max_attenuation:
            return name, constant
    raise ValueError("Stop band attenuation can't be more than 74 dB (Blackman window).")


def compute_N(constant, transition_band, fs):
    N = math.ceil(round(constant * fs / transition_band, 9))
    if N % 2 == 0:
        N += 1
    return N


def window_value(name, n, N):
    if name == "Rectangular":
        return 1.0
    if name == "Hanning":
        return 0.5 + 0.5 * math.cos(2 * math.pi * n / N)
    if name == "Hamming":
        return 0.54 + 0.46 * math.cos(2 * math.pi * n / N)

    if N == 1:
        return 1.0
    return (0.42 + 0.5 * math.cos(2 * math.pi * n / (N - 1))
            + 0.08 * math.cos(4 * math.pi * n / (N - 1)))


def adjust_frequencies(filter_type, fs, transition_band, f1, f2=None):
    half = transition_band / 2

    if filter_type == "Low pass":
        cutoffs = [f1 + half]
    elif filter_type == "High pass":
        cutoffs = [f1 - half]
    elif filter_type == "Band pass":
        cutoffs = [f1 - half, f2 + half]
    else:  # Band stop
        cutoffs = [f1 + half, f2 - half]

    if any(f <= 0 or f >= fs / 2 for f in cutoffs):
        raise ValueError(
            "The cut off frequencies (after adding/subtracting half the transition band) "
            "must be between 0 and Fs/2."
        )
    if len(cutoffs) == 2 and cutoffs[0] >= cutoffs[1]:
        raise ValueError("The transition band is too wide for this F1 and F2.")

    return [f / fs for f in cutoffs]


def ideal_low_pass(fc, n):
    if n == 0:
        return 2 * fc
    return math.sin(2 * math.pi * fc * n) / (math.pi * n)


def ideal_response(filter_type, cutoffs, n):
    delta = 1.0 if n == 0 else 0.0

    if filter_type == "Low pass":
        return ideal_low_pass(cutoffs[0], n)
    if filter_type == "High pass":
        return delta - ideal_low_pass(cutoffs[0], n)

    band = ideal_low_pass(cutoffs[1], n) - ideal_low_pass(cutoffs[0], n)
    if filter_type == "Band pass":
        return band
    return delta - band  # Band stop


def design_filter(filter_type, fs, attenuation, transition_band, f1, f2=None):
    if filter_type not in FILTER_TYPES:
        raise ValueError(f"Unknown filter type: {filter_type}")
    if fs <= 0 or transition_band <= 0 or attenuation <= 0:
        raise ValueError("Fs, stop band attenuation and transition band must be greater than 0.")
    if filter_type.startswith("Band"):
        if f2 is None:
            raise ValueError("Band filters need both F1 and F2.")
        if f1 >= f2:
            raise ValueError("F1 must be smaller than F2.")

    window, constant = choose_window(attenuation)
    N = compute_N(constant, transition_band, fs)
    cutoffs = adjust_frequencies(filter_type, fs, transition_band, f1, f2)

    half = (N - 1) // 2
    right = [
        ideal_response(filter_type, cutoffs, n) * window_value(window, n, N)
        for n in range(half + 1)
    ]
    coefficients = right[:0:-1] + right
    indices = list(range(-half, half + 1))

    info = {"type": filter_type, "window": window, "N": N, "cutoffs": cutoffs}
    return indices, coefficients, info


def apply_filter(signal, coefficients, method="direct"):
    if len(signal[1]) == 0:
        raise ValueError("The signal is empty.")

    if method == "direct":
        # convolution in the time domain
        return convolve_signals(signal, coefficients)

    x_idx, x = signal
    h_idx, h = coefficients
    x_start, h_start = min(x_idx), min(h_idx)
    x_length = max(x_idx) - x_start + 1
    length = x_length + len(h) - 1

    #circular convolution equals the linear one
    x_padded = [0.0] * length
    for n, value in zip(x_idx, x):
        x_padded[n - x_start] = value
    h_padded = list(h) + [0.0] * (length - len(h))

    X = fourier_transform(x_padded)
    H = fourier_transform(h_padded)
    Y = [a * b for a, b in zip(X, H)]
    y = [value.real for value in fourier_transform(Y, inverse=True)]

    start = x_start + h_start
    return list(range(start, start + length)), y


# ========================================================================================================

def read_specifications(file_path):
    values = {}
    with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            if "=" in line:
                key, value = line.split("=", 1)
                values[key.strip().lower()] = value.strip()

    try:
        filter_type = values["filtertype"].capitalize()
        band = filter_type.startswith("Band")
        return {
            "filter_type": filter_type,
            "fs": float(values["fs"]),
            "attenuation": float(values["stopbandattenuation"]),
            "transition_band": float(values["transitionband"]),
            "f1": float(values["f1" if band else "fc"]),
            "f2": float(values["f2"]) if band else None,
        }
    except KeyError as e:
        raise ValueError(f"This is not a filter specifications file (missing {e}).")


def save_coefficients(file_path, indices, coefficients):
    with open(file_path, "w") as f:
        f.write("0\n0\n%d\n" % len(coefficients))
        for n, value in zip(indices, coefficients):
            f.write(f"{n} {value:.10g}\n")
