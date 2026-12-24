import math
import cmath

#   DFT : X(k) = sum x(n) * e^(-j2*pi*k*n/N)
#   IDFT: x(n) = (1/N) * sum X(k) * e^(+j2*pi*k*n/N)

def fourier_transform(values, inverse=False):
    if len(values) == 0:
        raise ValueError("The signal is empty.")

    sign = 1 if inverse else -1
    output = []
   
    for k in range(len(values) ):
        total = 0j
        for n in range(len(values)):
            total += values[n] * cmath.exp(sign * 2j * math.pi * k * n / len(values))
        if inverse:
            total /= len(values)
        output.append(total)
    return output


def dft(samples, Fs):
    if Fs <= 0:
        raise ValueError("Sampling frequency must be greater than 0.")

    X = fourier_transform([complex(s) for s in samples], inverse=False)
    N = len(X)
    frequencies = [k * Fs / N for k in range(N)]
    amplitudes = [abs(c) for c in X]
    phases = [math.atan2(c.imag, c.real) for c in X]
    return frequencies, amplitudes, phases
#freq in Hz AND phases in RAD


def idft(amplitudes, phases):
    if len(amplitudes) != len(phases):
        raise ValueError("Amplitude and phase lists must have the same length.")

    X = [cmath.rect(a, p) for a, p in zip(amplitudes, phases)]
    x = fourier_transform(X, inverse=True)
    samples = [round(c.real, 6) + 0.0 for c in x]
    return list(range(len(samples))), samples


# ========================================================================================================




#  helpers
def _to_float(token):
    return float(token.strip().rstrip("fF"))


def _read_lines(file_path):
    # Supports .txt files and the .docx test-case files
    if file_path.lower().endswith(".docx"):
        import zipfile, re
        xml = zipfile.ZipFile(file_path).read("word/document.xml").decode("utf-8")
        xml = re.sub(r"</w:p>|<w:br/>", "\n", xml)
        return re.sub(r"<[^>]+>", "", xml).splitlines()
    with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
        return f.read().splitlines()


def read_amp_phase(file_path):
    amplitudes, phases = [], []
    if True:
        for line in _read_lines(file_path):
            parts = line.replace(",", " ").split()
            if len(parts) == 2:
                try:
                    a, p = _to_float(parts[0]), _to_float(parts[1])
                except ValueError:
                    continue
                amplitudes.append(a)
                phases.append(p)
    return amplitudes, phases


def save_amp_phase(file_path, amplitudes, phases):
    with open(file_path, "w") as f:
        f.write("0\n1\n%d\n" % len(amplitudes))
        for a, p in zip(amplitudes, phases):
            f.write(f"{a:.13f}f {p:.14f}f\n")


def save_signal(file_path, indices, samples):
    with open(file_path, "w") as f:
        f.write("0\n0\n%d\n" % len(samples))
        for i, s in zip(indices, samples):
            f.write(f"{i} {s:g}\n")


# Comparison 

def _norm_phase(p):
    return p % (2 * math.pi)


def compare_amplitude(expected, actual, tol=0.001):
    if len(expected) != len(actual):
        return False
    return all(abs(e - a) <= tol for e, a in zip(expected, actual))


def compare_phase(expected, actual, tol=0.0001):
    if len(expected) != len(actual):
        return False
    for e, a in zip(expected, actual):
        d = abs(_norm_phase(e) - _norm_phase(a))
        d = min(d, 2 * math.pi - d)      # -pi and +pi are the same angle
        if d > tol:
            return False
    return True
