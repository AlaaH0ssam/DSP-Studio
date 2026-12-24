
def moving_average(indices, samples, window_size):
    window_size = int(window_size)
    n_samples = len(samples)

    if window_size <= 0:
        raise ValueError("Window size must be greater than 0.")
    if window_size > n_samples:
        raise ValueError("Window size can't be larger than the number of samples.")

    out_indices = []
    out_samples = []

    for n in range(n_samples - window_size + 1):
        window = samples[n:n + window_size]
        out_indices.append(n)
        out_samples.append(sum(window) / window_size)

    return out_indices, out_samples


def first_derivative(indices, samples):
    out_indices = []
    out_samples = []

    for n in range(1, len(samples)):
        out_indices.append(n - 1)
        out_samples.append(samples[n] - samples[n - 1])

    return out_indices, out_samples


def second_derivative(indices, samples):
    out_indices = []
    out_samples = []

    for n in range(1, len(samples) - 1):
        out_indices.append(n - 1)
        out_samples.append(samples[n + 1] - 2 * samples[n] + samples[n - 1])

    return out_indices, out_samples


def convolve_signals(signal1, signal2):
    idx1, x = signal1
    idx2, h = signal2

    start = min(idx1) + min(idx2)
    end = max(idx1) + max(idx2)

    x_map = dict(zip(idx1, x))
    h_map = dict(zip(idx2, h))

    out_indices = []
    out_samples = []

    for n in range(start, end + 1):
        total = 0.0
        for k, xk in x_map.items():
            if (n - k) in h_map:
                total += xk * h_map[n - k]
        out_indices.append(n)
        out_samples.append(total)

    return out_indices, out_samples
