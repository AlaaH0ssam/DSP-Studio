def read_signal(file_path):
    indices = []
    samples = []

    with open(file_path, 'r') as file:
        for line in file:
            splitsLine = line.strip().split()

            if len(splitsLine) == 2:
                indices.append(int(splitsLine[0]))
                samples.append(float(splitsLine[1]))

    return indices, samples

def add_signals(*signals):
    start_index = min(min(indices) for indices, _ in signals)
    end_index = max(max(indices) for indices, _ in signals)

    outRangeIndices = []
    sampleAdder = []

    for n in range(start_index, end_index + 1):
        outRangeIndices.append(n)

        total = 0.0

        for indices, samples in signals:
            if n in indices:
                total += samples[indices.index(n)]
            else:
                total += 0.0

        sampleAdder.append(total)

    return outRangeIndices, sampleAdder



def multiply_signal(constant, indices, samples):
    result_samples = []

    for sample in samples:
        result_samples.append(sample * constant)

    return indices, result_samples


def subtract_signals(signal1, signal2):
    idx2, samples2 = signal2
    negated = multiply_signal(-1, idx2, samples2)
    return add_signals(signal1, negated)


def shift_signal(k, indices, samples):
    newIndices = [n - k for n in indices]
    return newIndices, list(samples)


def fold_signal(indices, samples):
    foldedIndices = [-index for index in indices]

    foldedIndices, foldedSamples = zip(
        *sorted(zip(foldedIndices, samples))
    )

    return list(foldedIndices), list(foldedSamples)
