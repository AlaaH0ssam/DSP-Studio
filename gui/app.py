import math
import os
import tkinter as tk
from tkinter import filedialog, simpledialog, messagebox, ttk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg


class DSPStudio:

    def __init__(
        self,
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
        moving_average=None,
        first_derivative=None,
        second_derivative=None,
        convolve_signals=None,
        compare_signals=None,
        fourier=None,
        correlation=None,
        filtering=None
    ):
        self.root = root
        self.result_title = "Result"
        self.display_mode = tk.StringVar(value="Both")  # Continuous / Discrete / Both

        # DSP functions from dsp/signal_operations.py
        self.read_signal = read_signal
        self.add_signals = add_signals
        self.multiply_signal = multiply_signal
        self.subtract_signals = subtract_signals
        self.shift_signal = shift_signal
        self.fold_signal = fold_signal
        self.quantize_signal = quantize_signal

        # Task 2 - Signal Generation functions
        self.generate_sine = generate_sine
        self.generate_cosine = generate_cosine

        # Task 5 - Moving Average / Sharpening / Convolution
        self.moving_average = moving_average
        self.first_derivative = first_derivative
        self.second_derivative = second_derivative
        self.convolve_signals = convolve_signals
        self.compare_signals = compare_signals

        # Task 6 - Fourier (dsp/fourier.py)
        self.fourier = fourier
        self.dft_data = None  # (freqs, amps, phases)

        # Task 7 - Correlation (dsp/correlation.py)
        self.correlation = correlation

        # Task 8 - FIR Filtering (dsp/fir_filter.py)
        self.filtering = filtering
        self.filter_specs = None      # last specifications entered by the user
        self.filter_coeffs = None     # (indices, h)
        self.filter_output = None     # (indices, y)
        self.filter_plot = None       # coefficients shown in the 3rd plot

        # Signals
        self.signal1 = None
        self.signal2 = None
        self.result = None
        self.quantized_signal = None
        self.quant_error = None


        # Window
        self.root.title("Digital Signal Processing GUI")
        self.root.geometry("1300x950")
        self.root.minsize(900, 800)

        self.style = ttk.Style()
        self.style.theme_use("clam")
        self.configure_styles()

        self.setup_gui()

    # =====================================================
    # Styles
    # =====================================================

    def configure_styles(self):
        BG_COLOR = "#f8f9fa"
        self.root.configure(bg=BG_COLOR)

        self.style.configure(".", background=BG_COLOR, font=("Segoe UI", 10))
        self.style.configure("TLabel", background=BG_COLOR, font=("Segoe UI", 10))
        self.style.configure("Header.TLabel", font=("Segoe UI", 12, "bold"), foreground="#2c3e50")
        self.style.configure("Status.TLabel", font=("Segoe UI", 9, "italic"), foreground="#7f8c8d")

        self.style.configure(
            "TButton",
            font=("Segoe UI", 10, "bold"),
            padding=(12, 9),
            borderwidth=0,
            focusthickness=0,
            background="#3498db",
            foreground="white"
        )
        self.style.map(
            "TButton",
            background=[("active", "#2980b9"), ("pressed", "#1f618d")],
            foreground=[("disabled", "#bdc3c7")]
        )

        self.style.configure("Action.TButton", background="#2ecc71")
        self.style.map("Action.TButton", background=[("active", "#27ae60"), ("pressed", "#1e8449")])

        self.style.configure("TLabelframe", background=BG_COLOR, relief="solid", borderwidth=1)
        self.style.configure(
            "TLabelframe.Label",
            font=("Segoe UI", 11, "bold"),
            foreground="#2c3e50",
            background=BG_COLOR
        )

    # =====================================================
    # Layout
    # =====================================================

    def setup_gui(self):
        # ---------- Top Menu Bar ----------
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)

        # Create the "Signal Generation" menu
        signal_gen_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Signal Generation", menu=signal_gen_menu)

        # Add the two required items exactly as named in the prompt
        signal_gen_menu.add_command(label="sine wave", command=self.generate_sine_signal)
        signal_gen_menu.add_command(label="cosine wave", command=self.generate_cosine_signal)

        # Task 5 menu
        task5_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Task 5", menu=task5_menu)
        task5_menu.add_command(label="Moving Average", command=self.do_moving_average)
        task5_menu.add_command(label="First Derivative", command=self.do_first_derivative)
        task5_menu.add_command(label="Second Derivative", command=self.do_second_derivative)
        task5_menu.add_command(label="Convolution", command=self.do_convolve)
        task5_menu.add_separator()
        task5_menu.add_command(label="Compare Result with File", command=self.do_compare_result)

        # Task 6 menu
        task6_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Fourier", menu=task6_menu)
        task6_menu.add_command(label="DFT (Signal 1)", command=self.do_dft)
        task6_menu.add_command(label="IDFT (from Amplitude/Phase file)", command=self.do_idft_file)
        task6_menu.add_separator()
        task6_menu.add_command(label="Compare with Test File (DFT / IDFT)", command=self.do_compare_dft)

        # Task 7 menu
        task7_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Correlation", menu=task7_menu)
        task7_menu.add_command(label="Normalized Correlation", command=self.do_normalized_correlation)
        task7_menu.add_command(label="Correlation (without normalization)", command=self.do_direct_correlation)
        task7_menu.add_command(label="Time Delay Analysis", command=self.do_time_delay)
        task7_menu.add_command(label="Template Matching (EOG Up / Down)", command=self.do_template_matching)
        task7_menu.add_separator()
        task7_menu.add_command(label="Compare Result with File", command=self.do_compare_result)

        # Task 8 menu
        task8_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Filtering", menu=task8_menu)
        task8_menu.add_command(label="FIR Filter", command=self.do_fir_filter)
        task8_menu.add_command(label="Save Coefficients", command=self.do_save_coefficients)
        task8_menu.add_separator()
        task8_menu.add_command(label="Compare with Test File", command=self.do_compare_filter)

        # ---------- Main Container ----------
        main_container = ttk.Frame(self.root, padding=15)
        main_container.pack(fill=tk.BOTH, expand=True)

        # ---------- Left control panel ----------
        controls_outer = ttk.Frame(main_container, width=350)
        controls_outer.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 15))
        controls_outer.pack_propagate(False)

        controls_canvas = tk.Canvas(controls_outer, bg="#f8f9fa", highlightthickness=0)
        controls_scroll = ttk.Scrollbar(controls_outer, orient=tk.VERTICAL, command=controls_canvas.yview)
        controls_canvas.configure(yscrollcommand=controls_scroll.set)
        controls_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        controls_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        controls_frame = ttk.Frame(controls_canvas)
        controls_window = controls_canvas.create_window((0, 0), window=controls_frame, anchor="nw")

        controls_frame.bind(
            "<Configure>",
            lambda e: controls_canvas.configure(scrollregion=controls_canvas.bbox("all"))
        )
        controls_canvas.bind(
            "<Configure>",
            lambda e: controls_canvas.itemconfig(controls_window, width=e.width - 4)
        )

        def _on_mousewheel(event):
            controls_canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

        controls_canvas.bind("<Enter>", lambda e: controls_canvas.bind_all("<MouseWheel>", _on_mousewheel))
        controls_canvas.bind("<Leave>", lambda e: controls_canvas.unbind_all("<MouseWheel>"))

        # 1. Load signals
        load_frame = ttk.LabelFrame(controls_frame, text=" 1. Load Signals ", padding=12)
        load_frame.pack(fill=tk.X, pady=(0, 15))

        ttk.Button(load_frame, text="Load Signal 1", command=self.load_sig1).pack(fill=tk.X, pady=(0, 4))
        self.signal1_label = ttk.Label(load_frame, text="Signal 1: Not Loaded", style="Status.TLabel")
        self.signal1_label.pack(anchor="w", pady=(0, 10))

        ttk.Button(load_frame, text="Load Signal 2", command=self.load_sig2).pack(fill=tk.X, pady=(0, 4))
        self.signal2_label = ttk.Label(load_frame, text="Signal 2: Not Loaded", style="Status.TLabel")
        self.signal2_label.pack(anchor="w")

        # Display mode
        display_frame = ttk.LabelFrame(controls_frame, text=" Display Mode ", padding=12)
        display_frame.pack(fill=tk.X, pady=(0, 15))

        for mode in ("Continuous", "Discrete", "Both"):
            ttk.Radiobutton(
                display_frame,
                text=mode,
                value=mode,
                variable=self.display_mode,
                command=self.update_plots
            ).pack(anchor="w", pady=2)

        # Signal generation (same as the menu)
        gen_frame = ttk.LabelFrame(controls_frame, text=" Signal Generation ", padding=12)
        gen_frame.pack(fill=tk.X, pady=(0, 15))

        ttk.Button(
            gen_frame, text="Generate Sine Wave",
            command=self.generate_sine_signal
        ).pack(fill=tk.X, pady=4)
        ttk.Button(
            gen_frame, text="Generate Cosine Wave",
            command=self.generate_cosine_signal
        ).pack(fill=tk.X, pady=4)

        # 2. Operations
        ops_frame = ttk.LabelFrame(controls_frame, text=" 2. Signal Operations ", padding=12)
        ops_frame.pack(fill=tk.X)

        ttk.Button(
            ops_frame, text="Add (Signal 1 + Signal 2)",
            command=self.do_add, style="Action.TButton"
        ).pack(fill=tk.X, pady=4)
        ttk.Button(
            ops_frame, text="Subtract (Signal 1 - Signal 2)",
            command=self.do_sub, style="Action.TButton"
        ).pack(fill=tk.X, pady=4)
        ttk.Button(ops_frame, text="Multiply by Constant", command=self.do_mult).pack(fill=tk.X, pady=4)
        ttk.Button(ops_frame, text="Shift Signal (Advance/Delay)", command=self.do_shift).pack(fill=tk.X, pady=4)
        ttk.Button(ops_frame, text="Fold Signal x[-n]", command=self.do_fold).pack(fill=tk.X, pady=4)
        # Task 3 Button
        ttk.Button(ops_frame, text="Quantize Signal", command=self.do_quantize, style="Action.TButton").pack(fill=tk.X, pady=4)

        # 3. Task 5
        task5_frame = ttk.LabelFrame(controls_frame, text=" 3. Smoothing / Sharpening / Convolution ", padding=12)
        task5_frame.pack(fill=tk.X, pady=(15, 0))

        ttk.Button(task5_frame, text="Moving Average", command=self.do_moving_average).pack(fill=tk.X, pady=4)
        ttk.Button(task5_frame, text="First Derivative  x(n)-x(n-1)", command=self.do_first_derivative).pack(fill=tk.X, pady=4)
        ttk.Button(task5_frame, text="Second Derivative", command=self.do_second_derivative).pack(fill=tk.X, pady=4)
        ttk.Button(
            task5_frame, text="Convolve (Signal 1 * Signal 2)",
            command=self.do_convolve, style="Action.TButton"
        ).pack(fill=tk.X, pady=4)
        ttk.Button(task5_frame, text="Compare Result with File", command=self.do_compare_result).pack(fill=tk.X, pady=(10, 4))

        # 4. Task 6 - Fourier
        task6_frame = ttk.LabelFrame(controls_frame, text=" 4. Fourier Transform ", padding=12)
        task6_frame.pack(fill=tk.X, pady=(15, 0))

        ttk.Button(task6_frame, text="DFT of Signal 1", command=self.do_dft, style="Action.TButton").pack(fill=tk.X, pady=4)
        ttk.Button(task6_frame, text="IDFT from Amplitude/Phase File", command=self.do_idft_file).pack(fill=tk.X, pady=4)
        ttk.Button(task6_frame, text="Compare with Test File (DFT / IDFT)", command=self.do_compare_dft).pack(fill=tk.X, pady=(10, 4))

        # 5. Task 7 - Correlation
        task7_frame = ttk.LabelFrame(controls_frame, text=" 5. Correlation ", padding=12)
        task7_frame.pack(fill=tk.X, pady=(15, 0))

        self.corr_method = tk.StringVar(value="direct")
        method_row = ttk.Frame(task7_frame)
        method_row.pack(fill=tk.X, pady=(0, 6))
        ttk.Label(method_row, text="Method:").pack(side=tk.LEFT, padx=(0, 8))
        ttk.Radiobutton(method_row, text="Direct", value="direct", variable=self.corr_method).pack(side=tk.LEFT, padx=(0, 8))
        ttk.Radiobutton(method_row, text="Fast (DFT)", value="fast", variable=self.corr_method).pack(side=tk.LEFT)

        ttk.Button(
            task7_frame, text="Normalized Correlation",
            command=self.do_normalized_correlation, style="Action.TButton"
        ).pack(fill=tk.X, pady=4)
        ttk.Button(task7_frame, text="Correlation (not normalized)", command=self.do_direct_correlation).pack(fill=tk.X, pady=4)
        ttk.Button(task7_frame, text="Time Delay Analysis", command=self.do_time_delay).pack(fill=tk.X, pady=4)
        ttk.Button(task7_frame, text="Template Matching (Up / Down)", command=self.do_template_matching).pack(fill=tk.X, pady=4)
        ttk.Button(task7_frame, text="Compare Result with File", command=self.do_compare_result).pack(fill=tk.X, pady=(10, 4))

        # 6. Task 8 - FIR Filtering
        task8_frame = ttk.LabelFrame(controls_frame, text=" 6. FIR Filtering ", padding=12)
        task8_frame.pack(fill=tk.X, pady=(15, 0))

        self.filter_method = tk.StringVar(value="direct")
        ttk.Button(
            task8_frame, text="FIR Filter (Signal 1)",
            command=self.do_fir_filter, style="Action.TButton"
        ).pack(fill=tk.X, pady=4)
        ttk.Button(task8_frame, text="Save Coefficients", command=self.do_save_coefficients).pack(fill=tk.X, pady=4)
        ttk.Button(task8_frame, text="Compare with Test File", command=self.do_compare_filter).pack(fill=tk.X, pady=(10, 4))
        self.filter_label = ttk.Label(task8_frame, text="No filter designed yet", style="Status.TLabel", justify="left")
        self.filter_label.pack(anchor="w", pady=(6, 0))

        # ---------- Right plots ----------
        plots_container = ttk.Frame(main_container)
        plots_container.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        plt.style.use(
            "seaborn-v0_8-whitegrid"
            if "seaborn-v0_8-whitegrid" in plt.style.available
            else "default"
        )
        # Changed from 2 plots to 3 plots to accommodate Error plot
        # Top row: Signal 1 and Signal 2 side by side (not on top of each other)
        # Rows 2 & 3: Result and Quantization Error (full width)
        self.figure = plt.figure(figsize=(7, 10))
        grid = self.figure.add_gridspec(3, 2)
        self.ax_sig1 = self.figure.add_subplot(grid[0, 0])
        self.ax_sig2 = self.figure.add_subplot(grid[0, 1])
        self.axes = [
            self.ax_sig1,
            self.figure.add_subplot(grid[1, :]),
            self.figure.add_subplot(grid[2, :])
        ]
        self.figure.patch.set_facecolor("#f8f9fa")
        self.figure.tight_layout(pad=3.5)

        self.canvas = FigureCanvasTkAgg(self.figure, master=plots_container)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

        self.update_plots()

    # =====================================================
    # Plot functions
    # =====================================================

    def style_axis(self, ax, title, color):
        ax.set_facecolor("white")
        ax.set_title(title, fontsize=11, fontweight="bold", color=color)
        ax.set_xlabel("Time Index (n)", fontsize=9)
        ax.set_ylabel("Amplitude", fontsize=9)
        ax.grid(True, linestyle="--", alpha=0.5)
        ax.axhline(0, color="#bdc3c7", linewidth=1.2)
        ax.axvline(0, color="#bdc3c7", linewidth=1.2)

    def draw_signal(self, ax, signal, color, label):
        if signal is None:
            return

        indices, samples = signal
        mode = self.display_mode.get()

        # Continuous representation
        if mode in ("Continuous", "Both"):
            ax.plot(
                indices, samples,
                color=color, linewidth=1.5,
                label=f"{label} (Continuous)"
            )

        # Discrete representation
        if mode in ("Discrete", "Both"):
            markerline, stemlines, baseline = ax.stem(
                indices, samples,
                basefmt=" ",
                label=f"{label} (Discrete)"
            )
            plt.setp(markerline, color=color, markersize=5, marker="o")
            plt.setp(stemlines, color=color, linewidth=1.2)

    def update_plots(self):
        # ---------- Plot 1: Signal 1 & Signal 2 (separate plots) ----------
        for ax, signal, color, name in (
            (self.ax_sig1, self.signal1, "#2980b9", "Signal 1"),
            (self.ax_sig2, self.signal2, "#27ae60", "Signal 2"),
        ):
            ax.clear()
            self.draw_signal(ax, signal, color, name)
            self.style_axis(ax, name, color)
            if signal is not None:
                ax.legend(loc="best", fontsize=8)

        # ---------- Plot 2: Result / Quantized ----------
        ax_res = self.axes[1]
        ax_res.clear()
        self.draw_signal(ax_res, self.result, "#c0392b", "Result")
        self.draw_signal(ax_res, self.quantized_signal, "#8e44ad", "Quantized")

        title_res = self.result_title if self.result is not None else "Quantized Signal"
        color_res = "#c0392b" if self.result is not None else "#8e44ad"
        self.style_axis(ax_res, title_res, color_res)
        if self.result is not None or self.quantized_signal is not None:
            ax_res.legend(loc="best", fontsize=8)

        # ---------- Plot 3: Quantization Error / Filter Coefficients ----------
        ax_err = self.axes[2]
        ax_err.clear()
        if self.filter_plot is not None and self.result is not None:
            self.draw_signal(ax_err, self.filter_plot, "#16a085", "h(n)")
            self.style_axis(ax_err, "Filter Coefficients h(n)", "#16a085")
            ax_err.legend(loc="best", fontsize=8)
        else:
            self.draw_signal(ax_err, self.quant_error, "#d35400", "Error")
            self.style_axis(ax_err, "Quantization Error", "#d35400")
            if self.quant_error is not None:
                ax_err.legend(loc="best", fontsize=8)

        self.figure.tight_layout(pad=3.5)
        self.canvas.draw()

    def show_result(self, result, title, filter_plot=None):
        self.result = result
        self.filter_plot = filter_plot
        self.result_title = title
        self.quantized_signal = None
        self.quant_error = None
        self.update_plots()

    # =====================================================
    # Load signals
    # =====================================================

    def _is_freq_file(self, file_path):
        """True if the file holds Amplitude/Phase pairs (frequency domain)."""
        if self.fourier is None:
            return False
        if file_path.lower().endswith(".docx"):
            return True
        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
            lines = [l.strip() for l in f if l.strip()]
        # Header: 1st line = domain (0 time, 1 frequency), 2nd line = periodic (0 no, 1 yes)
        if lines and lines[0] == "1":
            return True
        return any(t.lower().endswith("f") for l in lines[3:] for t in l.split())

    def load_sig1(self):
        file_path = filedialog.askopenfilename(
            title="Select Signal 1",
            filetypes=[("Text / Word Files", "*.txt *.docx"), ("All files", "*.*")]
        )
        if not file_path:
            return

        try:
            if self._is_freq_file(file_path):
                # Amplitude/Phase file -> reconstruct the signal with IDFT
                amps, phases = self.fourier.read_amp_phase(file_path)
                self.signal1 = self.fourier.idft(amps, phases)
                self.signal1_label.config(text="Signal 1: Reconstructed by IDFT", foreground="#8e44ad")
            else:
                self.signal1 = self.read_signal(file_path)
                self.signal1_label.config(text="Signal 1: Loaded", foreground="#27ae60")
            self.result = None
            self.result_title = "Result"
            self.update_plots()
        except Exception as e:
            messagebox.showerror("Error", f"Could not load Signal 1:\n{e}")

    def load_sig2(self):
        file_path = filedialog.askopenfilename(
            title="Select Signal 2",
            filetypes=[("Text / Word Files", "*.txt *.docx"), ("All files", "*.*")]
        )
        if not file_path:
            return

        try:
            if self._is_freq_file(file_path):
                # Amplitude/Phase file -> reconstruct the signal with IDFT
                amps, phases = self.fourier.read_amp_phase(file_path)
                self.signal2 = self.fourier.idft(amps, phases)
                self.signal2_label.config(text="Signal 2: Reconstructed by IDFT", foreground="#8e44ad")
            else:
                self.signal2 = self.read_signal(file_path)
                self.signal2_label.config(text="Signal 2: Loaded", foreground="#27ae60")
            self.result = None
            self.result_title = "Result"
            self.update_plots()
        except Exception as e:
            messagebox.showerror("Error", f"Could not load Signal 2:\n{e}")

    # =====================================================
    # Task 2 - Signal Generation
    # =====================================================

    def generate_signal_dialog(self, wave_type):
        dialog = tk.Toplevel(self.root)
        dialog.title(f"Generate {wave_type} Wave")
        dialog.configure(bg="#f8f9fa")
        dialog.resizable(False, False)
        dialog.transient(self.root)
        dialog.grab_set()

        outer = ttk.Frame(dialog, padding=20)
        outer.pack(fill=tk.BOTH, expand=True)

        ttk.Label(
            outer,
            text=f"{wave_type} Wave Generator",
            style="Header.TLabel"
        ).pack(anchor="w")

        formula = "A · sin(2πF·t + θ)" if wave_type == "Sine" else "A · cos(2πF·t + θ)"
        ttk.Label(outer, text=f"x(t) = {formula}", style="Status.TLabel").pack(anchor="w", pady=(2, 12))

        ttk.Separator(outer).pack(fill=tk.X, pady=(0, 12))

        # ---------- Parameters ----------
        params = ttk.LabelFrame(outer, text=" Parameters ", padding=12)
        params.pack(fill=tk.X)
        params.columnconfigure(1, weight=1)

        fields = [
            ("Amplitude (A)", "1"),
            ("Phase Shift θ (degrees)", "0"),
            ("Analog Frequency F (Hz)", "2"),
            ("Sampling Frequency Fs (Hz)", "50"),
        ]

        entries = []
        for row, (text, default) in enumerate(fields):
            ttk.Label(params, text=text).grid(row=row, column=0, sticky="w", pady=6, padx=(0, 12))
            entry = ttk.Entry(params, width=16, justify="center")
            entry.insert(0, default)
            entry.grid(row=row, column=1, sticky="ew", pady=6)
            entries.append(entry)

        amplitude_entry, phase_entry, frequency_entry, sampling_entry = entries

        # ---------- Target ----------
        target = ttk.LabelFrame(outer, text=" Generate into ", padding=12)
        target.pack(fill=tk.X, pady=(12, 0))

        signal_choice = tk.StringVar(value="Signal 1")
        ttk.Radiobutton(
            target, text="Signal 1", value="Signal 1", variable=signal_choice
        ).pack(side=tk.LEFT, padx=(0, 20))
        ttk.Radiobutton(
            target, text="Signal 2", value="Signal 2", variable=signal_choice
        ).pack(side=tk.LEFT)

        # ---------- Live hint ----------
        hint = ttk.Label(outer, text="", style="Status.TLabel")
        hint.pack(anchor="w", pady=(10, 0))

        def update_hint(*_):
            try:
                f = float(frequency_entry.get())
                fs = float(sampling_entry.get())
                if fs >= 2 * f:
                    hint.config(
                        text=f"✔ Sampling theorem satisfied (Fs ≥ {2 * f:g})",
                        foreground="#27ae60"
                    )
                else:
                    hint.config(
                        text=f"✘ Fs must be ≥ {2 * f:g}",
                        foreground="#c0392b"
                    )
            except ValueError:
                hint.config(text="", foreground="#7f8c8d")

        frequency_entry.bind("<KeyRelease>", update_hint)
        sampling_entry.bind("<KeyRelease>", update_hint)
        update_hint()

        # ---------- Generate ----------
        def generate():
            try:
                amplitude = float(amplitude_entry.get())
                # User enters degrees; the generator expects radians
                phase = math.radians(float(phase_entry.get()))
                frequency = float(frequency_entry.get())
                sampling_frequency = float(sampling_entry.get())

                if frequency <= 0 or sampling_frequency <= 0:
                    raise ValueError("Frequencies must be greater than 0.")

                # Sampling theorem
                if sampling_frequency < 2 * frequency:
                    messagebox.showerror(
                        "Invalid Sampling Frequency",
                        f"Sampling theorem is not satisfied!\n\n"
                        f"Fs must be >= 2F\n"
                        f"Fs = {sampling_frequency}\n"
                        f"2F = {2 * frequency}",
                        parent=dialog
                    )
                    return

                gen = self.generate_sine if wave_type == "Sine" else self.generate_cosine
                signal = gen(amplitude, phase, frequency, sampling_frequency)

                if signal_choice.get() == "Signal 1":
                    self.signal1 = signal
                    self.signal1_label.config(text="Signal 1: Generated", foreground="#27ae60")
                else:
                    self.signal2 = signal
                    self.signal2_label.config(text="Signal 2: Generated", foreground="#27ae60")

                self.result = None
                self.result_title = "Result"
                self.update_plots()
                dialog.destroy()

            except ValueError as e:
                messagebox.showerror(
                    "Invalid Input",
                    f"Please enter valid numeric values.\n\n{e}",
                    parent=dialog
                )
            except Exception as e:
                messagebox.showerror(
                    "Error",
                    f"Signal generation failed:\n{e}",
                    parent=dialog
                )

        # ---------- Buttons ----------
        btns = ttk.Frame(outer)
        btns.pack(fill=tk.X, pady=(16, 0))
        ttk.Button(btns, text="Cancel", command=dialog.destroy).pack(side=tk.RIGHT)
        ttk.Button(
            btns, text=f"Generate {wave_type}",
            command=generate, style="Action.TButton"
        ).pack(side=tk.RIGHT, padx=(0, 8))

        # ---------- Center on parent ----------
        dialog.update_idletasks()
        x = self.root.winfo_x() + (self.root.winfo_width() - dialog.winfo_width()) // 2
        y = self.root.winfo_y() + (self.root.winfo_height() - dialog.winfo_height()) // 3
        dialog.geometry(f"+{x}+{y}")

        dialog.bind("<Return>", lambda e: generate())
        dialog.bind("<Escape>", lambda e: dialog.destroy())
        amplitude_entry.focus_set()

    def generate_sine_signal(self):
        self.generate_signal_dialog("Sine")

    def generate_cosine_signal(self):
        self.generate_signal_dialog("Cosine")

    # =====================================================
    # Task 1 - Operations
    # =====================================================

    def do_add(self):
        if self.signal1 is None or self.signal2 is None:
            return messagebox.showwarning(
                "Warning",
                "Please load both signals first!"
            )

        try:
            result = self.add_signals(self.signal1, self.signal2)
            self.show_result(result, "Result: Addition")
        except Exception as e:
            messagebox.showerror("Error", f"Addition failed:\n{e}")

    def do_sub(self):
        if self.signal1 is None or self.signal2 is None:
            return messagebox.showwarning(
                "Warning",
                "Please load both signals first!"
            )

        try:
            result = self.subtract_signals(self.signal1, self.signal2)
            self.show_result(result, "Result: Subtraction")
        except Exception as e:
            messagebox.showerror("Error", f"Subtraction failed:\n{e}")

    def do_mult(self):
        if self.signal1 is None:
            return messagebox.showwarning(
                "Warning",
                "Please load Signal 1 first!"
            )

        constant = simpledialog.askfloat(
            "Input",
            "Enter multiplication constant:"
        )

        if constant is None:
            return

        try:
            result = self.multiply_signal(
                constant,
                self.signal1[0],
                self.signal1[1]
            )
            self.show_result(result, f"Result: Multiplied by {constant}")
        except Exception as e:
            messagebox.showerror("Error", f"Multiplication failed:\n{e}")

    def do_shift(self):
        if self.signal1 is None:
            return messagebox.showwarning(
                "Warning",
                "Please load Signal 1 first!"
            )

        k = simpledialog.askinteger(
            "Input",
            "Enter Shift Value (k):\n"
            "Positive = Advance (Left), "
            "Negative = Delay (Right)"
        )

        if k is None:
            return

        try:
            result = self.shift_signal(
                k,
                self.signal1[0],
                self.signal1[1]
            )
            self.show_result(result, f"Result: Shifted by {k}")
        except Exception as e:
            messagebox.showerror("Error", f"Shift failed:\n{e}")

    def do_fold(self):
        if self.signal1 is None:
            return messagebox.showwarning(
                "Warning",
                "Please load Signal 1 first!"
            )

        try:
            result = self.fold_signal(
                self.signal1[0],
                self.signal1[1]
            )
            self.show_result(result, "Result: Folded x[-n]")
        except Exception as e:
            messagebox.showerror("Error", f"Folding failed:\n{e}")
    # =====================================================
    # Task 3 - Quantization
    # =====================================================

    def do_quantize(self):
        if self.signal1 is None:
            return messagebox.showwarning("Warning", "Please load Signal 1 first!")

        dialog = tk.Toplevel(self.root)
        dialog.title("Quantize Signal")
        dialog.configure(bg="#f8f9fa")
        dialog.resizable(False, False)
        dialog.transient(self.root)
        dialog.grab_set()

        outer = ttk.Frame(dialog, padding=20)
        outer.pack(fill=tk.BOTH, expand=True)

        ttk.Label(outer, text="Quantization Settings", style="Header.TLabel").pack(anchor="w")
        ttk.Separator(outer).pack(fill=tk.X, pady=(5, 15))

        params = ttk.LabelFrame(outer, text=" Parameters ", padding=12)
        params.pack(fill=tk.X)
        params.columnconfigure(1, weight=1)

        ttk.Label(params, text="Input Type:").grid(row=0, column=0, sticky="w", pady=6, padx=(0, 12))
        input_type = tk.StringVar(value="Bits")
        ttk.Radiobutton(params, text="Number of Bits", value="Bits", variable=input_type).grid(row=0, column=1, sticky="w")
        ttk.Radiobutton(params, text="Number of Levels", value="Levels", variable=input_type).grid(row=0, column=2, sticky="w")

        ttk.Label(params, text="Value:").grid(row=1, column=0, sticky="w", pady=6, padx=(0, 12))
        val_entry = ttk.Entry(params, width=16, justify="center")
        val_entry.insert(0, "3") # Default 3 bits
        val_entry.grid(row=1, column=1, columnspan=2, sticky="ew", pady=6)

        def apply_quantize():
            try:
                val = int(val_entry.get())
                if val <= 0:
                    raise ValueError("Value must be greater than 0.")

                # Get the selected mode (Bits or Levels)
                mode = input_type.get()

                if mode == "Bits":
                    bits = val
                    levels = None
                else:
                    bits = None
                    levels = val

                # Run quantization
                indices, encoded, quantized, errors = self.quantize_signal(self.signal1[1], bits=bits, levels=levels)

                # Update plots
                self.quantized_signal = (self.signal1[0], quantized)
                self.quant_error = (self.signal1[0], errors)
                self.result = None
                self.result_title = "Result"
                self.update_plots()

                # Pass the 'mode' to the visualization function
                self.show_encoded_values(indices, encoded, quantized, errors, mode)

                dialog.destroy()
            except ValueError as e:
                messagebox.showerror("Invalid Input", f"Please enter a valid integer.\n\n{e}", parent=dialog)
            except Exception as e:
                messagebox.showerror("Error", f"Quantization failed:\n{e}", parent=dialog)

        btns = ttk.Frame(outer)
        btns.pack(fill=tk.X, pady=(16, 0))
        ttk.Button(btns, text="Cancel", command=dialog.destroy).pack(side=tk.RIGHT)
        ttk.Button(btns, text="Quantize", command=apply_quantize, style="Action.TButton").pack(side=tk.RIGHT, padx=(0, 8))

        dialog.update_idletasks()
        x = self.root.winfo_x() + (self.root.winfo_width() - dialog.winfo_width()) // 2
        y = self.root.winfo_y() + (self.root.winfo_height() - dialog.winfo_height()) // 3
        dialog.geometry(f"+{x}+{y}")
        dialog.bind("<Return>", lambda e: apply_quantize())
        dialog.bind("<Escape>", lambda e: dialog.destroy())
        val_entry.focus_set()

    def show_encoded_values(self, indices, encoded, quantized, errors, mode):
        win = tk.Toplevel(self.root)
        win.geometry("600x400")

        # Dynamically set columns and title based on the selected mode
        if mode == "Bits":
            # TestCase 1 Requirements: Only Encoded and Quantized
            win.title("Quantization Results (Bits Mode)")
            cols = ("Encoded", "Quantized")
        else:
            # TestCase 2 Requirements: Interval Index, Encoded, Quantized, Error
            win.title("Quantization Results (Levels Mode)")
            cols = ("Interval Index", "Encoded", "Quantized", "Error")

        tree = ttk.Treeview(win, columns=cols, show="headings")
        for col in cols:
            tree.heading(col, text=col)
            tree.column(col, width=120, anchor="center")
        tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Populate rows based on mode
        for i in range(len(encoded)):
            if mode == "Bits":
                tree.insert("", "end", values=(
                    encoded[i],
                    f"{quantized[i]:.4f}"
                ))
            else:
                tree.insert("", "end", values=(
                    indices[i],
                    encoded[i],
                    f"{quantized[i]:.4f}",
                    f"{errors[i]:.4f}"
                ))


    # =====================================================
    # Task 5 - Moving Average / Sharpening / Convolution
    # =====================================================

    def _task5_ready(self, func, name):
        if func is None:
            messagebox.showerror("Error", f"{name} function was not passed to the GUI (check main.py).")
            return False
        return True

    def do_moving_average(self):
        if not self._task5_ready(self.moving_average, "Moving Average"):
            return
        if self.signal1 is None:
            return messagebox.showwarning("Warning", "Please load Signal 1 first!")

        window = simpledialog.askinteger(
            "Moving Average",
            "Enter the window size (number of points):",
            minvalue=1
        )
        if window is None:
            return

        try:
            result = self.moving_average(self.signal1[0], self.signal1[1], window)
            self.show_result(result, f"Result: Moving Average (window = {window})")
        except Exception as e:
            messagebox.showerror("Error", f"Moving average failed:\n{e}")

    def do_first_derivative(self):
        if not self._task5_ready(self.first_derivative, "First Derivative"):
            return
        if self.signal1 is None:
            return messagebox.showwarning("Warning", "Please load Signal 1 first!")

        try:
            result = self.first_derivative(self.signal1[0], self.signal1[1])
            self.show_result(result, "Result: First Derivative  y(n) = x(n) - x(n-1)")
        except Exception as e:
            messagebox.showerror("Error", f"First derivative failed:\n{e}")

    def do_second_derivative(self):
        if not self._task5_ready(self.second_derivative, "Second Derivative"):
            return
        if self.signal1 is None:
            return messagebox.showwarning("Warning", "Please load Signal 1 first!")

        try:
            result = self.second_derivative(self.signal1[0], self.signal1[1])
            self.show_result(result, "Result: Second Derivative  y(n) = x(n+1) - 2x(n) + x(n-1)")
        except Exception as e:
            messagebox.showerror("Error", f"Second derivative failed:\n{e}")

    def do_convolve(self):
        if not self._task5_ready(self.convolve_signals, "Convolution"):
            return
        if self.signal1 is None or self.signal2 is None:
            return messagebox.showwarning("Warning", "Please load both signals first!")

        try:
            result = self.convolve_signals(self.signal1, self.signal2)
            self.show_result(result, "Result: Convolution (Signal 1 * Signal 2)")
        except Exception as e:
            messagebox.showerror("Error", f"Convolution failed:\n{e}")

    def do_compare_result(self):
        if not self._task5_ready(self.compare_signals, "CompareSignals"):
            return
        if self.result is None:
            return messagebox.showwarning("Warning", "There is no result to compare yet!")

        file_path = filedialog.askopenfilename(
            title="Select the expected output file",
            filetypes=[("Text Files", "*.txt"), ("All files", "*.*")]
        )
        if not file_path:
            return

        try:
            test_name = self.result_title.replace("Result: ", "")

            # Time delay: the expected file holds one value (e.g. 5/100), not a signal
            if test_name.startswith("Time Delay"):
                expected = self.correlation.read_expected_delay(file_path)
                if expected is None:
                    return messagebox.showwarning(
                        "Warning",
                        "This file has no expected time delay.\n"
                        "Please select: Fs and expected output.txt"
                    )
                msg = f"Your delay = {self.last_delay:g} s\nExpected delay = {expected:g} s"
                if abs(self.last_delay - expected) < 1e-6:
                    return messagebox.showinfo("Test Passed", "Time Delay passed successfully\n\n" + msg)
                return messagebox.showerror("Test Failed", "Time Delay failed\n\n" + msg)

            passed, msg = self.compare_signals(file_path, self.result[0], self.result[1], test_name)
            if passed:
                messagebox.showinfo("Test Passed", msg)
            else:
                messagebox.showerror("Test Failed", msg)
        except Exception as e:
            messagebox.showerror("Error", f"Comparison failed:\n{e}")


    # =====================================================
    # Task 6 - Fourier Transform (DFT / IDFT)
    # =====================================================

    def do_dft(self):
        if not self._task5_ready(self.fourier, "Fourier"):
            return
        if self.signal1 is None:
            return messagebox.showwarning("Warning", "Please load Signal 1 first!")

        fs = simpledialog.askfloat(
            "Sampling Frequency",
            "Enter the sampling frequency (Hz):",
            minvalue=0.000001
        )
        if fs is None:
            return

        try:
            freqs, amps, phases = self.fourier.dft(self.signal1[1], fs)
            self.dft_data = (freqs, amps, phases)
            self.show_spectrum(freqs, amps, phases, fs)
        except Exception as e:
            messagebox.showerror("Error", f"DFT failed:\n{e}")

    def show_spectrum(self, freqs, amps, phases, fs):
        win = tk.Toplevel(self.root)
        win.title(f"DFT - Frequency Domain (Fs = {fs:g} Hz)")
        win.geometry("1000x780")
        win.configure(bg="#f8f9fa")

        top = ttk.Frame(win, padding=10)
        top.pack(fill=tk.BOTH, expand=True)

        fig = plt.figure(figsize=(7, 5))
        fig.patch.set_facecolor("#f8f9fa")
        ax_a = fig.add_subplot(2, 1, 1)
        ax_p = fig.add_subplot(2, 1, 2)

        for ax, data, color, title, ylabel in (
            (ax_a, amps, "#2980b9", "Frequency vs Amplitude", "Amplitude"),
            (ax_p, phases, "#8e44ad", "Frequency vs Phase", "Phase (rad)"),
        ):
            ax.set_facecolor("white")
            markerline, stemlines, _ = ax.stem(freqs, data, basefmt=" ")
            plt.setp(markerline, color=color, markersize=6, marker="o")
            plt.setp(stemlines, color=color, linewidth=1.5)
            ax.set_title(title, fontsize=11, fontweight="bold", color=color)
            ax.set_xlabel("Frequency (Hz)", fontsize=9)
            ax.set_ylabel(ylabel, fontsize=9)
            ax.grid(True, linestyle="--", alpha=0.5)
            ax.axhline(0, color="#bdc3c7", linewidth=1.2)
        fig.tight_layout(pad=2.5)

        canvas = FigureCanvasTkAgg(fig, master=top)
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        canvas.draw()

        cols = ("k", "Frequency (Hz)", "Amplitude", "Phase (rad)")
        tree = ttk.Treeview(top, columns=cols, show="headings", height=6)
        for col in cols:
            tree.heading(col, text=col)
            tree.column(col, width=140, anchor="center")
        for k, (f, a, p) in enumerate(zip(freqs, amps, phases)):
            tree.insert("", "end", values=(k, f"{f:.4f}", f"{a:.6f}", f"{p:.6f}"))
        tree.pack(fill=tk.X, pady=(8, 0))

        btns = ttk.Frame(top)
        btns.pack(fill=tk.X, pady=(8, 0))
        ttk.Button(btns, text="Close", command=win.destroy).pack(side=tk.RIGHT)
        ttk.Button(btns, text="Reconstruct (IDFT)", command=self.do_idft_last, style="Action.TButton").pack(side=tk.RIGHT, padx=(0, 8))
        ttk.Button(btns, text="Save Amplitude/Phase", command=self.do_save_dft).pack(side=tk.RIGHT, padx=(0, 8))

        win.protocol("WM_DELETE_WINDOW", lambda: (plt.close(fig), win.destroy()))

    def do_save_dft(self):
        if self.dft_data is None:
            return messagebox.showwarning("Warning", "Run the DFT first!")
        path = filedialog.asksaveasfilename(
            title="Save Amplitude/Phase", defaultextension=".txt",
            filetypes=[("Text Files", "*.txt")]
        )
        if path:
            _, amps, phases = self.dft_data
            self.fourier.save_amp_phase(path, amps, phases)
            messagebox.showinfo("Saved", f"Saved to:\n{path}")

    def _show_idft(self, amps, phases, source):
        try:
            result = self.fourier.idft(amps, phases)
            self.show_result(result, f"Result: IDFT Reconstruction ({source})")
        except Exception as e:
            messagebox.showerror("Error", f"IDFT failed:\n{e}")

    def do_idft_last(self):
        if not self._task5_ready(self.fourier, "Fourier"):
            return
        if self.dft_data is None:
            return messagebox.showwarning("Warning", "Run the DFT first, or use IDFT from file.")
        _, amps, phases = self.dft_data
        self._show_idft(amps, phases, "last DFT")

    def do_idft_file(self):
        if not self._task5_ready(self.fourier, "Fourier"):
            return
        path = filedialog.askopenfilename(
            title="Select Amplitude/Phase file",
            filetypes=[("Text / Word Files", "*.txt *.docx"), ("All files", "*.*")]
        )
        if not path:
            return
        try:
            amps, phases = self.fourier.read_amp_phase(path)
            if not amps:
                raise ValueError("No amplitude/phase pairs found in the file.")
            self._show_idft(amps, phases, "from file")
        except Exception as e:
            messagebox.showerror("Error", f"Could not read file:\n{e}")

    def do_compare_dft(self):
        if not self._task5_ready(self.fourier, "Fourier"):
            return
        path = filedialog.askopenfilename(
            title="Select the expected output file (DFT or IDFT)",
            filetypes=[("Text / Word Files", "*.txt *.docx"), ("All files", "*.*")]
        )
        if not path:
            return

        # Time-domain file (index value) -> IDFT test: compare the Result plot
        if not self._is_freq_file(path):
            if self.result is None:
                return messagebox.showwarning("Warning", "Run the IDFT first!")
            passed, msg = self.compare_signals(path, self.result[0], self.result[1], "IDFT")
            if passed:
                return messagebox.showinfo("Test Passed", msg)
            return messagebox.showerror("Test Failed", msg)

        # Amplitude/Phase file -> DFT test
        if self.dft_data is None:
            return messagebox.showwarning("Warning", "Run the DFT first!")
        try:
            exp_a, exp_p = self.fourier.read_amp_phase(path)
            _, amps, phases = self.dft_data
            ok_a = self.fourier.compare_amplitude(exp_a, amps)
            ok_p = self.fourier.compare_phase(exp_p, phases)
            msg = (f"Amplitude: {'PASSED' if ok_a else 'FAILED'}\n"
                   f"Phase: {'PASSED' if ok_p else 'FAILED'}")
            if ok_a and ok_p:
                messagebox.showinfo("Test Passed", "DFT test case passed successfully.\n\n" + msg)
            else:
                messagebox.showerror("Test Failed", msg)
        except Exception as e:
            messagebox.showerror("Error", f"Comparison failed:\n{e}")

    # =====================================================
    # Task 7 - Correlation / Time Analysis / Template Matching
    # =====================================================

    def _correlate(self, normalized):
        if not self._task5_ready(self.correlation, "Correlation"):
            return
        if self.signal1 is None or self.signal2 is None:
            return messagebox.showwarning("Warning", "Please load both signals first!")

        try:
            method = self.corr_method.get()
            result = self.correlation.correlate(self.signal1[1], self.signal2[1], normalized, method)
            name = "Normalized Correlation" if normalized else "Correlation"
            self.show_result(result, f"Result: {name} ({method.capitalize()} Method)")
        except Exception as e:
            messagebox.showerror("Error", f"Correlation failed:\n{e}")

    def do_normalized_correlation(self):
        self._correlate(True)

    def do_direct_correlation(self):
        self._correlate(False)

    def do_time_delay(self):
        if not self._task5_ready(self.correlation, "Correlation"):
            return
        if self.signal1 is None or self.signal2 is None:
            return messagebox.showwarning("Warning", "Please load both signals first!")

        fs = simpledialog.askfloat(
            "Time Delay Analysis",
            "Enter the sampling frequency Fs (Hz):",
            minvalue=0.000001
        )
        if fs is None:
            return

        try:
            lag, delay, lags, corr = self.correlation.time_delay(self.signal1[1], self.signal2[1], fs)
            self.last_delay = delay
            self.show_result((lags, corr), f"Result: Time Delay = {lag}/{fs:g} = {delay:g} s")
            messagebox.showinfo(
                "Time Delay",
                f"Max correlation = {corr[lag]:.4f} at lag j = {lag}\n\n"
                f"Time delay = j / Fs = {lag}/{fs:g} = {delay:g} s"
            )
        except Exception as e:
            messagebox.showerror("Error", f"Time delay analysis failed:\n{e}")

    def do_template_matching(self):
        if not self._task5_ready(self.correlation, "Correlation"):
            return

        folder1 = filedialog.askdirectory(title="Select the Class 1 folder (down movement)")
        if not folder1:
            return
        folder2 = filedialog.askdirectory(title="Select the Class 2 folder (up movement)")
        if not folder2:
            return
        test_files = filedialog.askopenfilenames(
            title="Select the test signal(s)",
            filetypes=[("Text Files", "*.txt"), ("All files", "*.*")]
        )
        if not test_files:
            return

        try:
            class1 = self.correlation.read_class_folder(folder1)
            class2 = self.correlation.read_class_folder(folder2)
            results = []
            for path in test_files:
                test = self.correlation.read_samples(path)
                results.append(
                    (os.path.basename(path), self.correlation.template_matching(test, class1, class2))
                )
            self.show_template_results(results)
        except Exception as e:
            messagebox.showerror("Error", f"Template matching failed:\n{e}")

    def show_template_results(self, results):
        win = tk.Toplevel(self.root)
        win.title("Template Matching Results")
        win.geometry("820x700")
        win.configure(bg="#f8f9fa")

        outer = ttk.Frame(win, padding=12)
        outer.pack(fill=tk.BOTH, expand=True)

        # Final decision: large and colored, always visible under the table
        final = ttk.Frame(outer)
        final.pack(side=tk.BOTTOM, fill=tk.X, pady=(10, 0))
        movement = {
            1: ("▼  DOWN", "Class 1", "#d35400"),
            2: ("▲  UP", "Class 2", "#1e8449"),
        }
        for name, (winner, _, _, _, _) in results:
            text, class_name, color = movement[winner]
            row = tk.Frame(final, bg=color, padx=16, pady=6)
            row.pack(fill=tk.X, pady=3)
            tk.Label(row, text=name, bg=color, fg="white", font=("Segoe UI", 14, "bold")).pack(side=tk.LEFT)
            tk.Label(row, text=text, bg=color, fg="white", font=("Segoe UI", 24, "bold")).pack(side=tk.RIGHT)
            tk.Label(row, text=class_name, bg=color, fg="white", font=("Segoe UI", 14)).pack(side=tk.RIGHT, padx=(0, 20))

        ttk.Label(
            outer,
            text="Class score = average of the max correlation with its templates (mean removed)",
            style="Status.TLabel"
        ).pack(anchor="w", pady=(4, 8))

        cols = ("Test Signal", "Class", "Template", "Max Correlation")
        tree = ttk.Treeview(outer, columns=cols, show="headings")
        for col in cols:
            tree.heading(col, text=col)
            tree.column(col, width=160, anchor="center")
        tree.tag_configure("score", background="#d6eaf8", font=("Segoe UI", 10, "bold"))

        for name, (_, score1, score2, details1, details2) in results:
            for label, score, details in (
                ("Class 1 (down)", score1, details1),
                ("Class 2 (up)", score2, details2),
            ):
                for template, value in details:
                    tree.insert("", "end", values=(name, label, template, f"{value:.4f}"))
                tree.insert("", "end", values=(name, label, "AVERAGE", f"{score:.4f}"), tags=("score",))

        scroll = ttk.Scrollbar(outer, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=scroll.set)
        scroll.pack(side=tk.RIGHT, fill=tk.Y)
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

    # =====================================================
    # Task 8 - FIR Filtering
    # =====================================================

    def do_fir_filter(self):
        if not self._task5_ready(self.filtering, "Filtering"):
            return

        dialog = tk.Toplevel(self.root)
        dialog.title("FIR Filter")
        dialog.configure(bg="#f8f9fa")
        dialog.resizable(False, False)
        dialog.transient(self.root)
        dialog.grab_set()

        outer = ttk.Frame(dialog, padding=20)
        outer.pack(fill=tk.BOTH, expand=True)

        ttk.Label(outer, text="Filter Specifications", style="Header.TLabel").pack(anchor="w")
        ttk.Separator(outer).pack(fill=tk.X, pady=(5, 15))

        params = ttk.LabelFrame(outer, text=" Parameters ", padding=12)
        params.pack(fill=tk.X)
        params.columnconfigure(1, weight=1)

        ttk.Label(params, text="Filter type:").grid(row=0, column=0, sticky="w", pady=6, padx=(0, 12))
        filter_type = tk.StringVar(value="Low pass")
        type_box = ttk.Combobox(
            params, textvariable=filter_type, values=self.filtering.FILTER_TYPES, state="readonly", width=16
        )
        type_box.grid(row=0, column=1, sticky="ew", pady=6)

        labels, entries = {}, {}
        for row, (key, text) in enumerate((
            ("fs", "Sampling frequency Fs (Hz):"),
            ("attenuation", "Stop band attenuation (dB):"),
            ("transition_band", "Transition band (Hz):"),
            ("f1", "Cut off frequency Fc (Hz):"),
            ("f2", "F2 (Hz):"),
        ), start=1):
            labels[key] = ttk.Label(params, text=text)
            labels[key].grid(row=row, column=0, sticky="w", pady=6, padx=(0, 12))
            entries[key] = ttk.Entry(params, width=16, justify="center")
            entries[key].grid(row=row, column=1, sticky="ew", pady=6)

        def update_fields(*_):
            # Low / High need Fc only, Band pass / Band stop need F1 and F2
            if filter_type.get().startswith("Band"):
                labels["f1"].config(text="F1 (Hz):")
                labels["f2"].grid()
                entries["f2"].grid()
            else:
                labels["f1"].config(text="Cut off frequency Fc (Hz):")
                labels["f2"].grid_remove()
                entries["f2"].grid_remove()

        filter_type.trace_add("write", update_fields)

        def fill(specs):
            filter_type.set(specs["filter_type"])
            for key, entry in entries.items():
                entry.delete(0, tk.END)
                if specs[key] is not None:
                    entry.insert(0, f"{specs[key]:.10g}")

        def load_specs():
            path = filedialog.askopenfilename(
                title="Select Filter Specifications", parent=dialog,
                filetypes=[("Text Files", "*.txt"), ("All files", "*.*")]
            )
            if not path:
                return
            try:
                fill(self.filtering.read_specifications(path))
            except Exception as e:
                messagebox.showerror("Error", f"Could not read the specifications:\n{e}", parent=dialog)

        ttk.Button(params, text="Load from File", command=load_specs).grid(
            row=6, column=0, columnspan=2, sticky="ew", pady=(10, 0)
        )

        method_frame = ttk.LabelFrame(outer, text=" Filtering Method ", padding=12)
        method_frame.pack(fill=tk.X, pady=(12, 0))
        ttk.Radiobutton(
            method_frame, text="Direct (convolution)", value="direct", variable=self.filter_method
        ).pack(side=tk.LEFT, padx=(0, 12))
        ttk.Radiobutton(
            method_frame, text="Fast (DFT)", value="fast", variable=self.filter_method
        ).pack(side=tk.LEFT)

        def run(apply_to_signal):
            if apply_to_signal and self.signal1 is None:
                return messagebox.showwarning("Warning", "Please load Signal 1 first!", parent=dialog)
            try:
                specs = {"filter_type": filter_type.get(), "f2": None}
                for key, entry in entries.items():
                    if key == "f2" and not filter_type.get().startswith("Band"):
                        continue
                    specs[key] = float(entry.get())
            except ValueError:
                return messagebox.showerror("Invalid Input", "Please enter a valid number in every field.", parent=dialog)

            try:
                self.run_filter(specs, apply_to_signal)
                dialog.destroy()
            except Exception as e:
                messagebox.showerror("Error", f"Filtering failed:\n{e}", parent=dialog)

        btns = ttk.Frame(outer)
        btns.pack(fill=tk.X, pady=(16, 0))
        ttk.Button(btns, text="Cancel", command=dialog.destroy).pack(side=tk.RIGHT)
        ttk.Button(btns, text="Filter Signal 1", command=lambda: run(True), style="Action.TButton").pack(side=tk.RIGHT, padx=(0, 8))
        ttk.Button(btns, text="Coefficients Only", command=lambda: run(False)).pack(side=tk.RIGHT, padx=(0, 8))

        update_fields()
        if self.filter_specs is not None:
            fill(self.filter_specs)

        dialog.update_idletasks()
        x = self.root.winfo_x() + (self.root.winfo_width() - dialog.winfo_width()) // 2
        y = self.root.winfo_y() + (self.root.winfo_height() - dialog.winfo_height()) // 3
        dialog.geometry(f"+{x}+{y}")
        dialog.bind("<Escape>", lambda e: dialog.destroy())
        entries["fs"].focus_set()

    def run_filter(self, specs, apply_to_signal):
        indices, h, info = self.filtering.design_filter(**specs)
        coeffs = (indices, h)
        output = None
        if apply_to_signal:
            output = self.filtering.apply_filter(self.signal1, coeffs, self.filter_method.get())

        self.filter_specs = specs
        self.filter_coeffs = coeffs
        self.filter_output = output

        cutoffs = ", ".join(f"{f:g}" for f in info["cutoffs"])
        self.filter_label.config(
            text=f"{info['type']}  |  {info['window']} window\n"
                 f"N = {info['N']}\nNormalized cut off = {cutoffs}",
            foreground="#27ae60"
        )

        if apply_to_signal:
            method = self.filter_method.get().capitalize()
            self.show_result(output, f"Result: {info['type']} Filtered Signal ({method} Method)", coeffs)
        else:
            self.show_result(coeffs, f"Result: {info['type']} Filter Coefficients h(n)")

    def do_save_coefficients(self):
        if self.filter_coeffs is None:
            return messagebox.showwarning("Warning", "Design a filter first!")
        path = filedialog.asksaveasfilename(
            title="Save Filter Coefficients", defaultextension=".txt",
            initialfile="Coefficients.txt", filetypes=[("Text Files", "*.txt")]
        )
        if not path:
            return
        try:
            self.filtering.save_coefficients(path, *self.filter_coeffs)
            messagebox.showinfo("Saved", f"Saved to:\n{path}")
        except Exception as e:
            messagebox.showerror("Error", f"Could not save the coefficients:\n{e}")

    def do_compare_filter(self):
        if not self._task5_ready(self.compare_signals, "CompareSignals"):
            return
        if self.filter_coeffs is None:
            return messagebox.showwarning("Warning", "Design a filter first!")

        file_path = filedialog.askopenfilename(
            title="Select the expected coefficients or filtered signal",
            filetypes=[("Text Files", "*.txt"), ("All files", "*.*")]
        )
        if not file_path:
            return

        try:
            # The file is either the coefficients (N values) or the filtered signal
            expected = self.read_signal(file_path)[1]
            name = self.filter_specs["filter_type"]
            if self.filter_output is None or len(expected) == len(self.filter_coeffs[1]):
                actual, name = self.filter_coeffs, f"{name} Coefficients"
            else:
                actual, name = self.filter_output, f"{name} Filtered Signal"

            passed, msg = self.compare_signals(file_path, actual[0], actual[1], name)
            if len(expected) == len(actual[1]):
                error = max(abs(a - b) for a, b in zip(expected, actual[1]))
                msg += f"\n\nMax difference = {error:.2e}"
            if passed:
                messagebox.showinfo("Test Passed", msg)
            else:
                messagebox.showerror("Test Failed", msg)
        except Exception as e:
            messagebox.showerror("Error", f"Comparison failed:\n{e}")
