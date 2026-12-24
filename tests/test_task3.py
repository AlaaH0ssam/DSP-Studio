import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from dsp.signal_operations import read_signal
from dsp.quantization import quantize_signal
from tests.reference.QuanTest1 import QuantizationTest1
from tests.reference.QuanTest2 import QuantizationTest2

T = os.path.join(ROOT, "testcases", "task3_quantization")
p = lambda name: os.path.join(T, name)

# --- Run the Tests ---
if __name__ == "__main__":
    print("--- Running Test 1 (Requires 3 Bits / 8 Levels) ---")
    sig1 = read_signal(p("Quan1_input.txt"))
    # Pass the samples (sig1[1]) and specify 3 bits
    idx1, enc1, quant1, err1 = quantize_signal(sig1[1], bits=3)
    QuantizationTest1(p("Quan1_Out.txt"), enc1, quant1)

    print("\n--- Running Test 2 (Requires 2 Bits / 4 Levels) ---")
    sig2 = read_signal(p("Quan2_input.txt"))
    # Pass the samples (sig2[1]) and specify 2 bits
    idx2, enc2, quant2, err2 = quantize_signal(sig2[1], bits=2)
    QuantizationTest2(p("Quan2_Out.txt"), idx2, enc2, quant2, err2)