import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from dsp.compare_signals import ReadSignalFile as read_signal
from dsp.compare_signals import CompareSignals
from dsp.fourier import dft, idft, read_amp_phase, compare_amplitude, compare_phase

T = os.path.join(ROOT, "testcases", "task6_fourier")
p = lambda *names: os.path.join(T, *names)

if __name__ == "__main__":
    print("--- DFT ---")
    _, samples = read_signal(p("DFT", "input_Signal_DFT.txt"))
    expected_amps, expected_phases = read_amp_phase(p("DFT", "Output_Signal_DFT_A_Phase.txt"))
    _, amps, phases = dft(samples, 4)
    print("DFT amplitude", "passed" if compare_amplitude(expected_amps, amps) else "failed")
    print("DFT phase", "passed" if compare_phase(expected_phases, phases) else "failed")

    print("\n--- IDFT ---")
    amps, phases = read_amp_phase(p("IDFT", "Input_Signal_IDFT_A_Phase.txt"))
    CompareSignals(p("IDFT", "Output_Signal_IDFT.txt"), *idft(amps, phases), "IDFT")
