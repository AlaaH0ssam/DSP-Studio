import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from dsp.compare_signals import ReadSignalFile as read_signal
from dsp.compare_signals import CompareSignals
from dsp.correlation import correlate, time_delay, read_samples, read_class_folder, template_matching

T = os.path.join(ROOT, "testcases", "task7_correlation")
p = lambda *names: os.path.join(T, *names)

if __name__ == "__main__":
    print("--- Point 1: Correlation ---")
    _, x1 = read_signal(p("Corr_input signal1.txt"))
    _, x2 = read_signal(p("Corr_input signal2.txt"))
    CompareSignals(p("CorrOutput.txt"), *correlate(x1, x2), "Normalized Correlation (Direct)")
    CompareSignals(p("CorrOutput.txt"), *correlate(x1, x2, method="fast"), "Normalized Correlation (Fast)")

    # Section example: auto-correlation of {1,0,0,1} = {1/2, 1/4, 0, 1/4}
    for method in ("direct", "fast"):
        _, r = correlate([1, 0, 0, 1], [1, 0, 0, 1], normalized=False, method=method)
        ok = all(abs(a - b) < 1e-9 for a, b in zip(r, [0.5, 0.25, 0, 0.25]))
        print(f"Section auto-correlation ({method})", "passed" if ok else "failed")

    # Handwritten example (Periodic Case.jpg), without normalization
    _, r = correlate([4, 3, 1, 6], [5, 2, 3, 0], normalized=False)
    print("Periodic case", r, "passed" if r == [7.25, 11.75, 7.25, 8.75] else "failed")

    print("\n--- Point 2: Time Analysis ---")
    _, x1 = read_signal(p("TD_input signal1.txt"))
    _, x2 = read_signal(p("TD_input signal2.txt"))
    lag, delay, _, _ = time_delay(x1, x2, 100)
    print(f"Delay = {lag}/100 = {delay} s", "passed" if lag == 5 else "failed")

    print("\n--- Point 3: Template Matching ---")
    class1 = read_class_folder(p("Class 1"))
    class2 = read_class_folder(p("Class 2"))
    label = {1: "Class 1 (down movement)", 2: "Class 2 (up movement)"}
    for name, expected in (("Test1.txt", 2), ("Test2.txt", 1)):
        test = read_samples(p("Test Signals", name))
        winner, s1, s2, _, _ = template_matching(test, class1, class2)
        print(f"{name}: down = {s1:.4f}, up = {s2:.4f}  ->  {label[winner]}",
              "passed" if winner == expected else "failed")
