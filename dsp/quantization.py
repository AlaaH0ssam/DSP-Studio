import math

def quantize_signal(samples, bits=None, levels=None):
    if bits is not None:
        num_bits = int(bits)
        num_levels = 2 ** num_bits
    elif levels is not None:
        num_levels = int(levels)
        num_bits = math.ceil(math.log2(num_levels)) if num_levels > 1 else 1
        num_levels = 2 ** num_bits
    else:
        raise ValueError("Either bits or levels must be provided.")

    min_val = min(samples)
    max_val = max(samples)

    if min_val == max_val:
        delta = 1.0
    else:
        delta = (max_val - min_val) / num_levels

    interval_indices = []
    encoded_values = []
    quantized_values = []
    errors = []

    for x in samples:
        k = math.floor((x - min_val) / delta)
        if k >= num_levels:
            k = num_levels - 1
        if k < 0:
            k = 0

        encoded = format(k, f'0{num_bits}b')
        start = min_val + k * delta
        end = min_val + (k + 1) * delta

        midpoint = (start + end) / 2
        error = midpoint - x

        interval_indices.append(k + 1)
        encoded_values.append(encoded)
        quantized_values.append(midpoint)
        errors.append(error)

    return interval_indices, encoded_values, quantized_values, errors