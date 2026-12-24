
import math

def generate_sine(amplitude, phase, analog_frequency, sampling_frequency):
    if sampling_frequency < 2 * analog_frequency:
        raise ValueError(
            "Sampling frequency must satisfy Fs >= 2F"
        )

    indices = []
    samples = []

    number_of_samples = int(sampling_frequency)

    for n in range(number_of_samples):
        t = n / sampling_frequency

        value = amplitude * math.sin(
            2 * math.pi * analog_frequency * t + phase
        )

        indices.append(n)
        samples.append(value)

    return indices, samples


def generate_cosine(amplitude, phase, analog_frequency, sampling_frequency):
    if sampling_frequency < 2 * analog_frequency:
        raise ValueError(
            "Sampling frequency must satisfy Fs >= 2F"
        )

    indices = []
    samples = []

    number_of_samples = int(sampling_frequency)

    for n in range(number_of_samples):
        t = n / sampling_frequency

        value = amplitude * math.cos(
            2 * math.pi * analog_frequency * t + phase
        )

        indices.append(n)
        samples.append(value)

    return indices, samples

