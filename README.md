# DSP Studio

A desktop application for Digital Signal Processing, built with Python, Tkinter and Matplotlib. It loads or generates signals, processes them, plots the results, and checks them against expected output files.

The DSP algorithms (DFT, convolution, correlation, FIR design and the rest) are written from scratch in plain Python. Matplotlib is used only for plotting.

![Main window: an ECG signal after low pass filtering](docs/images/main_window.png)

## Features

| Area | What it does |
|---|---|
| **Signal operations** | Add, subtract, multiply by a constant, shift (advance / delay), fold |
| **Signal generation** | Sine and cosine waves, with a check that `Fs >= 2F` |
| **Quantization** | By number of bits or levels; shows the encoded values, quantized signal and error |
| **Time domain** | Moving average, first and second derivative, convolution |
| **Fourier transform** | DFT (amplitude and phase against frequency) and IDFT reconstruction |
| **Correlation** | Direct or fast (DFT) method, normalized or not; time delay analysis; template matching |
| **FIR filters** | Low pass, high pass, band pass and band stop, applied by convolution or through the DFT |

Signals can be displayed as continuous, discrete or both.

## Getting started

Requires Python 3.8 or newer.

```bash
git clone <repository-url>
cd <repository-folder>
pip install -r requirements.txt
python main.py
```

Tkinter comes with the standard Python installer on Windows and macOS. On Debian or Ubuntu, install it with `sudo apt install python3-tk`.

### Quick example: filter an ECG signal

1. Click **Load Signal 1** and choose `testcases/task8_fir_filter/Testcase 2/ecg400.txt`.
2. Under **FIR Filtering**, click **FIR Filter (Signal 1)**.
3. Click **Load from File** and choose `Filter Specifications.txt` from the same folder.
4. Click **Filter Signal 1** to plot the filtered signal and the coefficients.
5. Click **Compare with Test File** and choose `ecg_low_pass_filtered.txt` to check the result.

## Project structure

```
.
├── main.py                    # Starts the application
├── requirements.txt
├── dsp/                       # Algorithms, independent of the GUI
│   ├── signal_operations.py   # Task 1
│   ├── signal_generation.py   # Task 2
│   ├── quantization.py        # Task 3
│   ├── time_domain.py         # Task 5
│   ├── fourier.py             # Task 6
│   ├── correlation.py         # Task 7
│   ├── fir_filter.py          # Task 8
│   └── compare_signals.py     # Compares a result with an expected output file
├── gui/
│   └── app.py                 # The Tkinter interface
├── tests/
│   ├── run_all.py             # Runs every test
│   ├── test_task*.py
│   └── reference/             # Comparison functions supplied with the course
├── testcases/                 # Input signals and expected outputs, by task
└── docs/
    ├── assignments/           # Task descriptions
    └── images/
```

## Tests

```bash
python tests/run_all.py        # all tests
python tests/test_task8.py     # a single task
```

The tests cover tasks 1, 3, 5, 6, 7 and 8. Task 2 (signal generation) has no supplied test cases.

## Signal file format

Time domain signals are text files with three header lines, followed by one `index value` pair per line:

```
0          <- 0 = time domain, 1 = frequency domain
0          <- 0 = not periodic, 1 = periodic
3          <- number of samples
0 1.5
1 2.0
2 -0.5
```

Frequency domain files start with `1` and hold `amplitude phase` pairs, with the phase in radians. Loading one as a signal reconstructs it with the IDFT.

The template matching files are different: they hold one sample per line and have no header.

## How it works

### FIR filter design

Filters use the window method, `h(n) = hd(n) · w(n)`. The window is the first one in this table that meets the requested stop band attenuation:

| Window | Attenuation up to | Number of coefficients |
|---|---|---|
| Rectangular | 21 dB | `N = 0.9 · Fs / transition band` |
| Hanning | 44 dB | `N = 3.1 · Fs / transition band` |
| Hamming | 53 dB | `N = 3.3 · Fs / transition band` |
| Blackman | 74 dB | `N = 5.5 · Fs / transition band` |

`N` is rounded up to an odd number, and the cut off frequencies are moved by half the transition band and divided by `Fs`.

### Template matching

A test signal is compared with every template of two classes of EOG (eye movement) signals, down and up. The class with the higher average of maximum normalized correlations wins.

![Template matching results](docs/images/template_matching.png)
