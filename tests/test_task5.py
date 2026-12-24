import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from dsp.compare_signals import ReadSignalFile as read_signal
from dsp.time_domain import moving_average, first_derivative, second_derivative, convolve_signals
from dsp.compare_signals import CompareSignals

T = os.path.join(ROOT, "testcases", "task5_time_domain")
p = lambda name: os.path.join(T, name)

if __name__ == "__main__":
    print("--- Moving Average ---")
    sig = read_signal(p("MovingAvg_input.txt"))
    CompareSignals(p("MovingAvg_out1.txt"), *moving_average(*sig, 3), "Moving Average (window=3)")
    CompareSignals(p("MovingAvg_out2.txt"), *moving_average(*sig, 5), "Moving Average (window=5)")

    print("\n--- Sharpening ---")
    sig = read_signal(p("Derivative_input.txt"))
    CompareSignals(p("1st_derivative_out.txt"), *first_derivative(*sig), "First Derivative")
    CompareSignals(p("2nd_derivative_out.txt"), *second_derivative(*sig), "Second Derivative")

    print("\n--- Convolution ---")
    s1 = read_signal(p("Signal 1.txt"))
    s2 = read_signal(p("Signal 2.txt"))
    CompareSignals(p("Conv_output.txt"), *convolve_signals(s1, s2), "Convolution")
