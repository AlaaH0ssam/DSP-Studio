import math
import os

from dsp.fourier import fourier_transform


def correlate(samples1, samples2, normalized=True, method="direct"):
    N = len(samples1)

    if N == 0 or len(samples2) == 0:
        raise ValueError("The signals are empty.")
    
    if N != len(samples2):
        raise ValueError(
            f"Both signals must have the same number of samples ({N} and {len(samples2)})."
        )

    if method == "fast":
        X1 = fourier_transform(samples1)
        X2 = fourier_transform(samples2)
        product = [a.conjugate() * b for a, b in zip(X1, X2)]
        r = [value.real / N for value in fourier_transform(product, inverse=True)]
    else:
        #direct method 
        r = []
        for j in range(N):
            total = 0.0
            for n in range(N):
                total += samples1[n] * samples2[(n + j) % N]
            r.append(total / N)

    if normalized:
        energy1 = sum(x * x for x in samples1)
        energy2 = sum(x * x for x in samples2)
        Y = math.sqrt(energy1 * energy2) / N
        if Y == 0:
            raise ValueError("Can't normalize: one of the signals is all zeros.")
        r = [value / Y for value in r]

    return list(range(N)), r



def time_delay(samples1, samples2, sampling_frequency):

    if sampling_frequency <= 0:
        raise ValueError("Sampling frequency must be greater than 0.")

    lags, corr = correlate(samples1, samples2)

    lag = max(lags, key=lambda j: abs(corr[j]))

    return lag, lag / sampling_frequency, lags, corr


# matching
def read_samples(file_path):
    samples = []
    with open(file_path, "r") as f:
        for line in f:
            line = line.strip()
            if line:
                samples.append(float(line))
    if not samples:
        raise ValueError(f"No samples found in {os.path.basename(file_path)}")
    return samples

def remove_mean(samples):
    mean = sum(samples) / len(samples)
    return [x - mean for x in samples]


def template_matching(test_samples, class1, class2):
    test = remove_mean(test_samples)

    def score(templates):
        details = []
        for name, samples in templates:
            _, corr = correlate(test, remove_mean(samples))
            details.append((name, max(corr)))
        return sum(value for _, value in details) / len(details), details

    score1, details1 = score(class1)
    score2, details2 = score(class2)
    winner = 1 if score1 > score2 else 2
    return winner, score1, score2, details1, details2

#-----------------------------------------------------------------------------------------------
#read the real value from test file for comparasion
def read_expected_delay(file_path):
    with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            if "output" in line.lower() and "=" in line:
                value = line.split("=")[1].strip()
                try:
                    if "/" in value:
                        top, bottom = value.split("/")
                        return float(top) / float(bottom)
                    return float(value)
                except (ValueError, ZeroDivisionError):
                    return None
    return None

def read_class_folder(folder):
    names = sorted(n for n in os.listdir(folder) if n.lower().endswith(".txt"))
    if not names:
        raise ValueError(f"No .txt template files found in:\n{folder}")
    return [(name, read_samples(os.path.join(folder, name))) for name in names]

