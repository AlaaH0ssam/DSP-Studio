import tkinter as tk

from dsp.signal_operations import (
    read_signal,
    add_signals,
    multiply_signal,
    subtract_signals,
    shift_signal,
    fold_signal
)

from dsp.signal_generation import (
    generate_sine,
    generate_cosine
)
from dsp.quantization import quantize_signal
from dsp.time_domain import (
    moving_average,
    first_derivative,
    second_derivative,
    convolve_signals
)
from dsp.compare_signals import CompareSignals
from dsp import fourier, correlation, fir_filter
from gui.app import DSPStudio


if __name__ == "__main__":

    root = tk.Tk()

    app = DSPStudio(
        root,
        read_signal,
        add_signals,
        multiply_signal,
        subtract_signals,
        shift_signal,
        fold_signal,
        generate_sine,
        generate_cosine,
        quantize_signal,
        moving_average,
        first_derivative,
        second_derivative,
        convolve_signals,
        CompareSignals,
        fourier,
        correlation,
        fir_filter
    )

    root.mainloop()