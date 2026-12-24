import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from dsp.compare_signals import ReadSignalFile as read_signal
from dsp.compare_signals import CompareSignals
from dsp.fir_filter import read_specifications, design_filter, apply_filter

T = os.path.join(ROOT, "testcases", "task8_fir_filter")

# (test case, expected output file); odd = coefficients, even = filtered ECG
TESTS = (
    (1, "LPFCoefficients.txt"), (2, "ecg_low_pass_filtered.txt"),
    (3, "HPFCoefficients.txt"), (4, "ecg_high_pass_filtered.txt"),
    (5, "BPFCoefficients.txt"), (6, "ecg_band_pass_filtered.txt"),
    (7, "BSFCoefficients.txt"), (8, "ecg_band_stop_filtered.txt"),
)


def max_error(file_path, samples):
    return max(abs(a - b) for a, b in zip(read_signal(file_path)[1], samples))


if __name__ == "__main__":
    for number, output in TESTS:
        folder = os.path.join(T, f"Testcase {number}")
        expected = os.path.join(folder, output)
        indices, h, info = design_filter(**read_specifications(os.path.join(folder, "Filter Specifications.txt")))
        print(f"\n--- Testcase {number}: {info['type']}, {info['window']}, N = {info['N']} ---")

        if number % 2:
            CompareSignals(expected, indices, h, "Coefficients")
            print(f"max error = {max_error(expected, h):.2e}")
        else:
            ecg = read_signal(os.path.join(folder, "ecg400.txt"))
            for method in ("direct", "fast"):
                result = apply_filter(ecg, (indices, h), method)
                CompareSignals(expected, *result, f"Filtered ECG ({method})")
                print(f"max error = {max_error(expected, result[1]):.2e}")
