import tkinter as tk
from tkinter import ttk, messagebox


class PercentageCalculatorApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()

        # Window config
        self.title("Percentage Calculator • Modern UI")
        self.geometry("720x560")
        self.minsize(680, 520)
        self.configure(bg="#0b1020")
        self._center_window()

        # Theming
        self.style = ttk.Style(self)
        try:
            self.style.theme_use("clam")
        except tk.TclError:
            pass
        self._set_theme()

        # Layout
        self.columnconfigure(0, weight=1)

        # Gradient backdrop
        self.bg_canvas = tk.Canvas(self, bd=0, highlightthickness=0, relief="flat")
        self.bg_canvas.grid(row=0, column=0, sticky="nsew")
        self.rowconfigure(0, weight=1)
        self.bind("<Configure>", lambda e: self._draw_background_gradient())

        container = ttk.Frame(self, style="Card.TFrame")
        container.place(relx=0.5, rely=0.5, anchor="center")
        container.configure(width=640, height=460)
        container.grid_propagate(False)
        container.columnconfigure(0, weight=1)
        container.columnconfigure(0, weight=1)

        # Header
        header = ttk.Label(
            container,
            text="📊 Percentage Calculator",
            style="Header.TLabel",
            anchor="center",
            justify="center",
            wraplength=480,
        )
        header.grid(row=0, column=0, sticky="ew", pady=(16, 4))

        sub = ttk.Label(
            container,
            text="Clean • Fast • Beautiful",
            style="SubHeader.TLabel",
            anchor="center",
            justify="center",
        )
        sub.grid(row=1, column=0, sticky="ew", pady=(0, 12))

        # Inputs frame
        inputs = ttk.Frame(container)
        inputs.grid(row=2, column=0, sticky="ew", pady=(4, 12), padx=12)
        inputs.columnconfigure(1, weight=1)

        total_label = ttk.Label(inputs, text="Total Marks", style="Label.TLabel")
        total_label.grid(row=0, column=0, sticky="w", padx=(0, 12), pady=6)
        self.total_var = tk.StringVar()
        self.active_entry: ttk.Entry | None = None
        total_entry = ttk.Entry(inputs, textvariable=self.total_var, style="Entry.TEntry")
        total_entry.grid(row=0, column=1, sticky="ew", pady=6)
        total_entry.insert(0, "e.g. 100")
        total_entry.bind("<FocusIn>", lambda e: (self._clear_placeholder(total_entry, "e.g. 100"), self._set_active_entry(total_entry)))

        obtained_label = ttk.Label(inputs, text="Obtained Marks", style="Label.TLabel")
        obtained_label.grid(row=1, column=0, sticky="w", padx=(0, 12), pady=6)
        self.obtained_var = tk.StringVar()
        obtained_entry = ttk.Entry(inputs, textvariable=self.obtained_var, style="Entry.TEntry")
        obtained_entry.grid(row=1, column=1, sticky="ew", pady=6)
        obtained_entry.insert(0, "e.g. 78")
        obtained_entry.bind("<FocusIn>", lambda e: (self._clear_placeholder(obtained_entry, "e.g. 78"), self._set_active_entry(obtained_entry)))

        # CTA + Result
        actions = ttk.Frame(container)
        actions.grid(row=3, column=0, sticky="ew", pady=(6, 4), padx=12)
        actions.columnconfigure(0, weight=1)
        actions.columnconfigure(1, weight=1)

        calc_btn = ttk.Button(actions, text="Calculate", style="Primary.TButton", command=self._on_calculate)
        calc_btn.grid(row=0, column=0, sticky="ew", padx=(0, 8))

        clear_btn = ttk.Button(actions, text="Clear", style="Ghost.TButton", command=self._on_clear)
        clear_btn.grid(row=0, column=1, sticky="ew", padx=(8, 0))

        # Gauge + Result
        gauge_wrap = ttk.Frame(container, style="CardInner.TFrame")
        gauge_wrap.grid(row=4, column=0, sticky="nsew", pady=(8, 8), padx=12)
        gauge_wrap.columnconfigure(0, weight=1)

        self.gauge_canvas = tk.Canvas(gauge_wrap, width=220, height=220, bd=0, highlightthickness=0, relief="flat", bg="#111827")
        self.gauge_canvas.grid(row=0, column=0, pady=(10, 4))
        self._gauge_value = 0.0
        self._draw_gauge(0.0)

        self.result_label = ttk.Label(
            gauge_wrap,
            text="Your Percentage will appear here",
            style="Result.TLabel",
            anchor="center",
            justify="center",
            wraplength=480,
        )
        self.result_label.grid(row=1, column=0, sticky="ew", pady=(8, 4))

        # Grade message label
        self.grade_label = ttk.Label(
            gauge_wrap,
            text="Grade will appear here",
            style="Grade.TLabel",
            anchor="center",
            justify="center",
            wraplength=520,
        )
        self.grade_label.grid(row=2, column=0, sticky="ew", pady=(2, 6))

        # Keypad (numeric pad at bottom)
        keypad = ttk.Frame(container)
        keypad.grid(row=5, column=0, sticky="ew", pady=(12, 6), padx=12)
        for i in range(3):
            keypad.columnconfigure(i, weight=1)

        buttons = [
            ("7", 0, 0), ("8", 0, 1), ("9", 0, 2),
            ("4", 1, 0), ("5", 1, 1), ("6", 1, 2),
            ("1", 2, 0), ("2", 2, 1), ("3", 2, 2),
            ("0", 3, 0), (".", 3, 1), ("C", 3, 2),
        ]

        for text, r, c in buttons:
            style = "Key.TButton" if text not in ("C",) else "Warn.TButton"
            btn = ttk.Button(keypad, text=text, style=style, command=lambda v=text: self._on_keypad_press(v))
            btn.grid(row=r, column=c, sticky="ew", padx=4, pady=4)

        ac_btn = ttk.Button(keypad, text="AC", style="Danger.TButton", command=self._on_clear_all)
        ac_btn.grid(row=3, column=3, sticky="ew", padx=4, pady=4)
        keypad.columnconfigure(3, weight=1)

        # Footer
        foot = ttk.Label(container, text="Press Enter to calculate • 'C' clears field • 'AC' clears all", style="Hint.TLabel")
        foot.grid(row=6, column=0, sticky="e", pady=(6, 0), padx=12)

        # Key bindings
        self.bind("<Return>", lambda e: self._on_calculate())

    def _center_window(self) -> None:
        self.update_idletasks()
        width = self.winfo_width() or 560
        height = self.winfo_height() or 420
        x = (self.winfo_screenwidth() // 2) - (width // 2)
        y = (self.winfo_screenheight() // 2) - (height // 2)
        self.geometry(f"{width}x{height}+{x}+{y}")

    def _set_theme(self) -> None:
        # Colors
        bg = "#0b1020"
        card = "#111827"
        text = "#e5e7eb"    # gray-200
        subtext = "#a1a1aa"  # zinc-400
        primary = "#6366f1"  # indigo-500
        primary_hover = "#4f46e5"  # indigo-600
        danger = "#ef4444"   # red-500
        success = "#22c55e"  # green-500

        self.style.configure("TFrame", background=bg)
        self.style.configure("Card.TFrame", background=card, relief="flat")
        self.style.configure("CardInner.TFrame", background=card, relief="flat")
        self.style.configure("Header.TLabel", background=card, foreground=text, font=("Segoe UI Variable Display", 20, "bold"))
        self.style.configure("SubHeader.TLabel", background=card, foreground=subtext, font=("Segoe UI", 10))
        self.style.configure("Label.TLabel", background=card, foreground=text, font=("Segoe UI", 11))
        self.style.configure("Hint.TLabel", background=card, foreground=subtext, font=("Segoe UI", 9))
        self.style.configure("Result.TLabel", background=card, foreground=success, font=("Segoe UI Variable Display", 16, "bold"))
        self.style.configure("Grade.TLabel", background=card, foreground="#a1a1aa", font=("Segoe UI Variable Display", 15, "bold"))

        self.style.configure("TLabel", background=card, foreground=text)

        # Entries
        self.style.configure(
            "Entry.TEntry",
            fieldbackground="#0b1220",
            foreground=text,
            bordercolor="#1f2937",
            lightcolor=primary,
            darkcolor="#1f2937",
            insertcolor=text,
            padding=10,
            relief="flat",
        )

        # Buttons
        self.style.configure(
            "Primary.TButton",
            background=primary,
            foreground="#ffffff",
            bordercolor=primary,
            focusthickness=3,
            focuscolor=primary,
            font=("Segoe UI Semibold", 12),
            padding=(16, 12),
        )
        self.style.map(
            "Primary.TButton",
            background=[("active", primary_hover)],
        )

        self.style.configure(
            "Ghost.TButton",
            background="#1f2937",
            foreground=text,
            bordercolor="#374151",
            focusthickness=3,
            focuscolor="#374151",
            font=("Segoe UI", 11),
            padding=(16, 12),
        )
        self.style.map(
            "Ghost.TButton",
            background=[("active", "#2b3648")],
        )

        # Keypad buttons
        self.style.configure(
            "Key.TButton",
            background="#1f2937",
            foreground=text,
            bordercolor="#374151",
            font=("Segoe UI", 13, "bold"),
            padding=(12, 12),
        )
        self.style.map("Key.TButton", background=[("active", "#2b3648")])

        self.style.configure(
            "Warn.TButton",
            background="#f59e0b",
            foreground="#111827",
            bordercolor="#d97706",
            font=("Segoe UI", 13, "bold"),
            padding=(12, 12),
        )
        self.style.map("Warn.TButton", background=[("active", "#d97706")])

        self.style.configure(
            "Danger.TButton",
            background="#ef4444",
            foreground="#111827",
            bordercolor="#dc2626",
            font=("Segoe UI", 13, "bold"),
            padding=(12, 12),
        )
        self.style.map("Danger.TButton", background=[("active", "#dc2626")])

    @staticmethod
    def _parse_float(value: str) -> float | None:
        try:
            return float(value)
        except (TypeError, ValueError):
            return None

    @staticmethod
    def _clear_placeholder(entry: ttk.Entry, placeholder: str) -> None:
        if entry.get().strip() == placeholder:
            entry.delete(0, tk.END)

    def _on_clear(self) -> None:
        self.total_var.set("")
        self.obtained_var.set("")
        self.result_label.configure(text="Your Percentage will appear here", foreground="#22c55e")
        self._animate_gauge_to(0.0)
        self.grade_label.configure(text="Grade will appear here", foreground="#a1a1aa")

    def _on_clear_all(self) -> None:
        self._on_clear()

    def _set_active_entry(self, entry: ttk.Entry) -> None:
        self.active_entry = entry

    def _insert_into_active(self, value: str) -> None:
        entry = self.active_entry
        if entry is None:
            # Default to total field if nothing focused yet
            for child in entry.master.winfo_children() if entry else []:
                pass
            return
        text = entry.get()
        if value == "." and "." in text:
            return
        try:
            index = entry.index(tk.INSERT)
        except tk.TclError:
            index = tk.END
        entry.insert(index, value)

    def _on_keypad_press(self, value: str) -> None:
        if value == "C":
            self._on_clear_active()
            return
        self._insert_into_active(value)

    def _on_clear_active(self) -> None:
        if self.active_entry is not None:
            self.active_entry.delete(0, tk.END)

    def _on_calculate(self) -> None:
        total_text = (self.total_var.get() or "").strip()
        obtained_text = (self.obtained_var.get() or "").strip()

        total = self._parse_float(total_text)
        obtained = self._parse_float(obtained_text)

        if total is None or obtained is None:
            self._show_error("Please enter valid numeric values for both fields.")
            return

        if total <= 0:
            self._show_error("Total marks must be greater than 0.")
            return

        if obtained < 0:
            self._show_error("Obtained marks cannot be negative.")
            return

        if obtained > total:
            if not messagebox.askyesno(
                "Confirm",
                "Obtained marks exceed Total marks. Continue calculation?",
                parent=self,
            ):
                return

        percentage = (100.0 / total) * obtained
        self.result_label.configure(
            text=f"Your Percentage is → {percentage:.2f} %",
            foreground="#22c55e",
        )
        self._animate_gauge_to(max(0.0, min(100.0, percentage)))
        grade, desc, color, band = self._grade_for_percentage(percentage)
        self.grade_label.configure(text=f"{band}  •  {grade} — {desc}", foreground=color)

    def _show_error(self, message: str) -> None:
        self.result_label.configure(text=message, foreground="#ef4444")

        # Keyboard: 'c' clears active field, 'C' too
        self.bind("c", lambda e: self._on_clear_active())
        self.bind("C", lambda e: self._on_clear_active())

    # Visuals
    def _draw_background_gradient(self) -> None:
        w = self.winfo_width()
        h = self.winfo_height()
        self.bg_canvas.configure(width=w, height=h)
        self.bg_canvas.delete("all")
        # soft diagonal gradient stripes
        for i in range(0, h, 6):
            ratio = i / max(1, h)
            r = int(15 + (30 * ratio))
            g = int(23 + (16 * ratio))
            b = int(42 + (28 * ratio))
            color = f"#{r:02x}{g:02x}{b:02x}"
            self.bg_canvas.create_rectangle(0, i, w, i + 6, outline="", fill=color)
        # glow accents
        self.bg_canvas.create_oval(-120, -80, 220, 260, outline="", fill="#1f294a")
        self.bg_canvas.create_oval(w-260, h-240, w+60, h+60, outline="", fill="#1b2a5a")

    def _draw_gauge(self, percent: float) -> None:
        c = self.gauge_canvas
        c.delete("all")
        size = 220
        pad = 14
        x0, y0, x1, y1 = pad, pad, size - pad, size - pad
        thickness = 18
        inner_pad = pad + thickness

        # background ring (full circle track)
        c.create_oval(x0, y0, x1, y1, fill="", outline="#1f2937", width=thickness)

        # progress draw
        start_angle = -90
        extent = 360 * (percent / 100.0)
        fill_color = "#6366f1" if percent < 50 else ("#22c55e" if percent < 85 else "#f59e0b")
        if percent >= 100.0:
            # Explicit full ring fill to avoid Tk's 360° wrap quirk
            c.create_oval(x0, y0, x1, y1, fill=fill_color, outline=fill_color, width=thickness)
        elif percent > 0.0:
            c.create_arc(x0, y0, x1, y1, start=start_angle, extent=extent, style="pieslice", outline="", fill=fill_color)

        # cut inner hole to create donut appearance
        c.create_oval(inner_pad, inner_pad, size - inner_pad, size - inner_pad, outline="", fill="#111827")

        # inner text
        c.create_text(size/2, size/2, text=f"{percent:.1f}%", fill="#e5e7eb", font=("Segoe UI Variable Display", 22, "bold"))

    def _animate_gauge_to(self, target: float) -> None:
        target = max(0.0, min(100.0, target))
        step = 1.2
        current = self._gauge_value
        direction = 1 if target > current else -1

        def tick() -> None:
            nonlocal current
            if (direction == 1 and current >= target) or (direction == -1 and current <= target):
                current = target
                self._gauge_value = current
                self._draw_gauge(current)
                return
            current += step * direction
            self._gauge_value = current
            self._draw_gauge(max(0.0, min(100.0, current)))
            self.after(12, tick)

        tick()

    # Grading
    @staticmethod
    def _grade_for_percentage(percent: float) -> tuple[str, str, str, str]:
        # Returns (grade, description, color, band_text)
        if percent >= 90:
            return ("A+", "Outstanding", "#22c55e", "90–100%")
        if percent >= 80:
            return ("A", "Excellent", "#22c55e", "80–89%")
        if percent >= 70:
            return ("B", "Very Good", "#22c55e", "70–79%")
        if percent >= 60:
            return ("C", "Good", "#eab308", "60–69%")
        if percent >= 50:
            return ("D", "Average", "#f59e0b", "50–59%")
        if percent >= 40:
            return ("d", "Below Average", "#f59e0b", "40–49%")
        return ("f", "Fail / Unsatisfactory", "#ef4444", "Below 40%")


def main() -> None:
    app = PercentageCalculatorApp()
    app.mainloop()


if __name__ == "__main__":
    main()


