from __future__ import annotations

import random
import tkinter as tk
from tkinter import ttk

from controller.controller import SimulationResult, run_simulation

DEFAULT_WAVELENGTH_NM = 500.0
DEFAULT_SLIT_SEPARATION_MM = 0.10
DEFAULT_SCREEN_DISTANCE_M = 1.00
DEFAULT_NUM_PHOTONS = 1000
DEFAULT_EMISSION_RATE = 4
MIN_EMISSION_RATE = 1
MAX_EMISSION_RATE = 25
MIN_WAVELENGTH_NM = 380.0
MAX_WAVELENGTH_NM = 780.0
WAVELENGTH_STEP_NM = 10.0

NUM_SCREEN_POINTS = 121
SCREEN_HALF_WIDTH_M = 0.015
TICK_MS = 30

CANVAS_WIDTH = 680
CANVAS_HEIGHT = 380
CANVAS_MARGIN = 40


def build_screen_positions(
    half_width: float = SCREEN_HALF_WIDTH_M, count: int = NUM_SCREEN_POINTS
) -> list[float]:
    """Return evenly spaced screen y positions across ``[-half_width, half_width]``."""
    if count < 2:
        raise ValueError("Screen point count must be at least 2.")
    step = (2.0 * half_width) / (count - 1)
    return [-half_width + i * step for i in range(count)]


def parse_simulation_inputs(
    wavelength_nm_text: str,
    slit_separation_mm_text: str,
    screen_distance_m_text: str,
    num_photons_text: str,
) -> tuple[float, list[float], float, int]:
    """Parse and validate UI entry strings into SI simulation parameters."""
    try:
        wavelength_nm = float(wavelength_nm_text.strip())
    except ValueError as exc:
        raise ValueError("Wavelength must be a valid number (in nm).") from exc
    if wavelength_nm <= 0:
        raise ValueError("Wavelength must be greater than 0 nm.")

    try:
        slit_sep_mm = float(slit_separation_mm_text.strip())
    except ValueError as exc:
        raise ValueError("Slit separation must be a valid number (in mm).") from exc
    if slit_sep_mm <= 0:
        raise ValueError("Slit separation must be greater than 0 mm.")

    try:
        screen_distance_m = float(screen_distance_m_text.strip())
    except ValueError as exc:
        raise ValueError("Screen distance must be a valid number (in m).") from exc
    if screen_distance_m <= 0:
        raise ValueError("Screen distance must be greater than 0 m.")

    try:
        num_photons = int(num_photons_text.strip())
    except ValueError as exc:
        raise ValueError("Number of photons must be a whole number.") from exc
    if num_photons <= 0:
        raise ValueError("Number of photons must be greater than 0.")

    half_sep_m = (slit_sep_mm * 1e-3) / 2.0
    return (
        wavelength_nm * 1e-9,
        [-half_sep_m, half_sep_m],
        screen_distance_m,
        num_photons,
    )


def wavelength_nm_to_rgb(wavelength_nm: float) -> tuple[int, int, int]:
    """Approximate visible wavelength (380-780 nm) as an ``(r, g, b)`` tuple."""
    wl = max(MIN_WAVELENGTH_NM, min(MAX_WAVELENGTH_NM, float(wavelength_nm)))
    if wl < 440:
        r, g, b = -(wl - 440) / 60.0, 0.0, 1.0
    elif wl < 490:
        r, g, b = 0.0, (wl - 440) / 50.0, 1.0
    elif wl < 510:
        r, g, b = 0.0, 1.0, -(wl - 510) / 20.0
    elif wl < 580:
        r, g, b = (wl - 510) / 70.0, 1.0, 0.0
    elif wl < 645:
        r, g, b = 1.0, -(wl - 645) / 65.0, 0.0
    else:
        r, g, b = 1.0, 0.0, 0.0

    if wl < 420:
        factor = 0.35 + 0.65 * (wl - 380) / 40.0
    elif wl > 700:
        factor = 0.35 + 0.65 * (780 - wl) / 80.0
    else:
        factor = 1.0

    gamma = 0.8
    return (
        int(round(255 * ((r * factor) ** gamma))) if r > 0 else 0,
        int(round(255 * ((g * factor) ** gamma))) if g > 0 else 0,
        int(round(255 * ((b * factor) ** gamma))) if b > 0 else 0,
    )


def _scale_hex(rgb: tuple[int, int, int], intensity: float) -> str:
    """Blend an RGB color with the dark background by ``intensity`` (0..1)."""
    bg_r, bg_g, bg_b = 17, 24, 39
    t = max(0.0, min(1.0, intensity))
    r = int(round(bg_r + (rgb[0] - bg_r) * t))
    g = int(round(bg_g + (rgb[1] - bg_g) * t))
    b = int(round(bg_b + (rgb[2] - bg_b) * t))
    return f"#{r:02x}{g:02x}{b:02x}"


class DoubleSlitApp:
    """Interactive Tkinter application for the double-slit experiment."""

    def __init__(self, root: tk.Tk) -> None:
        """Build widgets, bind keys, and start live simulation."""
        self.root = root
        self.root.title("Double-Slit Simulation")

        self.wavelength_var = tk.StringVar(value=f"{DEFAULT_WAVELENGTH_NM:.0f}")
        self.slit_sep_var = tk.StringVar(value=f"{DEFAULT_SLIT_SEPARATION_MM:.2f}")
        self.distance_var = tk.StringVar(value=f"{DEFAULT_SCREEN_DISTANCE_M:.2f}")
        self.photons_var = tk.StringVar(value=str(DEFAULT_NUM_PHOTONS))

        self.show_wave_var = tk.BooleanVar(value=True)
        self.show_photons_var = tk.BooleanVar(value=True)
        self.error_var = tk.StringVar(value="")
        self.status_var = tk.StringVar(value="")

        self.emission_rate = DEFAULT_EMISSION_RATE
        self.paused = False
        self._current_wavelength_nm = DEFAULT_WAVELENGTH_NM
        self._rng = random.Random()
        self._in_flight: list[list[float]] = []
        self._hit_counts: dict[float, int] = {}
        self.last_result: SimulationResult | None = None

        self._build_controls()
        self.canvas = tk.Canvas(
            root,
            width=CANVAS_WIDTH,
            height=CANVAS_HEIGHT,
            bg="#111827",
            highlightthickness=1,
            highlightbackground="#374151",
        )
        self.canvas.pack(padx=12, pady=(4, 4), fill=tk.BOTH, expand=True)

        ttk.Label(root, textvariable=self.status_var).pack(
            anchor="w", padx=12, pady=(0, 8)
        )

        self._bind_keys()
        self.run()
        self.root.after(TICK_MS, self._tick)

    def _build_controls(self) -> None:
        """Create parameter entries, sliders, toggles, and action buttons."""
        panel = ttk.Frame(self.root, padding=10)
        panel.pack(fill=tk.X)

        self._wavelength_scale = self._add_param_row(
            panel, 0, "Wavelength (nm):", self.wavelength_var, 380, 780, 1
        )
        self._add_param_row(
            panel, 1, "Slit separation (mm):", self.slit_sep_var, 0.05, 0.50, 0.01
        )
        self._add_param_row(
            panel, 2, "Screen distance (m):", self.distance_var, 0.50, 3.00, 0.05
        )
        self._add_param_row(
            panel, 3, "Photons:", self.photons_var, 50, 5000, 50, is_int=True
        )

        bar = ttk.Frame(panel)
        bar.grid(row=4, column=0, columnspan=3, sticky="w", pady=(8, 0))

        ttk.Checkbutton(
            bar, text="Wave intensity", variable=self.show_wave_var, command=self.redraw
        ).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Checkbutton(
            bar, text="Photon hits", variable=self.show_photons_var, command=self.redraw
        ).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(bar, text="Run", command=self.run).pack(side=tk.LEFT, padx=(0, 6))
        self.pause_btn = ttk.Button(bar, text="Pause", command=self.toggle_pause)
        self.pause_btn.pack(side=tk.LEFT, padx=(0, 6))
        ttk.Button(bar, text="Reset", command=self.reset_hits).pack(side=tk.LEFT)

        ttk.Label(
            panel, textvariable=self.error_var, foreground="#b91c1c"
        ).grid(row=5, column=0, columnspan=3, sticky="w", pady=(4, 0))

    def _add_param_row(
        self,
        parent: ttk.Frame,
        row: int,
        label: str,
        var: tk.StringVar,
        min_val: float,
        max_val: float,
        step: float,
        is_int: bool = False,
    ) -> ttk.Scale:
        """Add a labeled entry field paired with a slider."""
        ttk.Label(parent, text=label).grid(row=row, column=0, sticky="w", pady=2)
        ttk.Entry(parent, textvariable=var, width=10).grid(
            row=row, column=1, padx=8, pady=2
        )

        def on_scale(value: str) -> None:
            num = float(value)
            if is_int:
                var.set(str(int(round(num / step) * step)))
            else:
                var.set(f"{num:.2f}" if step < 1 else f"{num:.0f}")

        scale = ttk.Scale(
            parent,
            from_=min_val,
            to=max_val,
            orient=tk.HORIZONTAL,
            length=240,
            command=on_scale,
        )
        try:
            scale.set(float(var.get()))
        except ValueError:
            scale.set(min_val)
        scale.grid(row=row, column=2, sticky="ew", pady=2)
        parent.columnconfigure(2, weight=1)
        return scale

    def _bind_keys(self) -> None:
        """Bind arrow keys for intensity/wavelength, Space for pause, R for reset."""
        self.root.bind("<Up>", lambda _e: self._change_intensity(1))
        self.root.bind("<Down>", lambda _e: self._change_intensity(-1))
        self.root.bind("<Right>", lambda _e: self._change_wavelength(WAVELENGTH_STEP_NM))
        self.root.bind("<Left>", lambda _e: self._change_wavelength(-WAVELENGTH_STEP_NM))
        self.root.bind("<space>", lambda _e: self.toggle_pause())
        self.root.bind("r", lambda _e: self.reset_hits())
        self.root.bind("R", lambda _e: self.reset_hits())

    def _change_intensity(self, delta: int) -> None:
        """Adjust photons emitted per frame."""
        self.emission_rate = max(
            MIN_EMISSION_RATE, min(MAX_EMISSION_RATE, self.emission_rate + delta)
        )
        self._update_status()

    def _change_wavelength(self, delta_nm: float) -> None:
        """Adjust wavelength in nm and re-run simulation."""
        try:
            current = float(self.wavelength_var.get().strip())
        except ValueError:
            current = DEFAULT_WAVELENGTH_NM
        updated = max(MIN_WAVELENGTH_NM, min(MAX_WAVELENGTH_NM, current + delta_nm))
        self.wavelength_var.set(f"{updated:.0f}")
        self._wavelength_scale.set(updated)
        self.run()

    def toggle_pause(self) -> None:
        """Toggle pause state."""
        self.paused = not self.paused
        self.pause_btn.configure(text="Resume" if self.paused else "Pause")
        self._update_status()

    def reset_hits(self) -> None:
        """Clear accumulated hits and flying photons."""
        self._hit_counts.clear()
        self._in_flight.clear()
        self._update_status()
        self.redraw()

    def _update_status(self) -> None:
        """Update status text."""
        state = "Paused" if self.paused else "Running"
        total = sum(self._hit_counts.values())
        self.status_var.set(
            f"{state} | Wavelength: {self._current_wavelength_nm:.0f} nm "
            f"| Intensity: {self.emission_rate}/frame | Hits: {total} "
            f"| Keys: Up/Down intensity, Left/Right wavelength, Space pause, R reset"
        )

    def _tick(self) -> None:
        """Advance in-flight photons and update the canvas."""
        if not self.paused and self.last_result is not None:
            screen_y = self.last_result.screen_y
            intensities = self.last_result.intensities
            if sum(intensities) > 0:
                for _ in range(self.emission_rate):
                    target_y = self._rng.choices(screen_y, weights=intensities, k=1)[0]
                    # [progress 0..1, target_y, speed]
                    self._in_flight.append([0.0, target_y, self._rng.uniform(0.08, 0.15)])

            still_flying: list[list[float]] = []
            for p in self._in_flight:
                p[0] += p[2]
                if p[0] >= 1.0:
                    y_hit = p[1]
                    self._hit_counts[y_hit] = self._hit_counts.get(y_hit, 0) + 1
                else:
                    still_flying.append(p)
            self._in_flight = still_flying
            self._update_status()
            self.redraw()

        self.root.after(TICK_MS, self._tick)

    def run(self) -> bool:
        """Validate inputs, run simulation, and redraw."""
        try:
            wavelength_m, slit_positions_m, screen_distance_m, num_photons = (
                parse_simulation_inputs(
                    self.wavelength_var.get(),
                    self.slit_sep_var.get(),
                    self.distance_var.get(),
                    self.photons_var.get(),
                )
            )
            screen_y = build_screen_positions()
            result = run_simulation(
                screen_y=screen_y,
                slit_positions=slit_positions_m,
                screen_distance=screen_distance_m,
                wavelength=wavelength_m,
                num_photons=num_photons,
            )
        except ValueError as exc:
            self.error_var.set(str(exc))
            return False

        self.last_result = result
        self._current_wavelength_nm = wavelength_m * 1e9
        self._in_flight.clear()
        self._hit_counts.clear()
        for hit in result.photon_hits:
            self._hit_counts[hit] = self._hit_counts.get(hit, 0) + 1

        self.error_var.set("")
        self._update_status()
        self.redraw()
        return True

    def redraw(self) -> None:
        """Draw wave curve, photon histogram, and flying particles."""
        self.canvas.delete("all")

        left = CANVAS_MARGIN
        right = CANVAS_WIDTH - CANVAS_MARGIN
        top = CANVAS_MARGIN
        bottom = CANVAS_HEIGHT - CANVAS_MARGIN
        width = right - left
        height = bottom - top

        self.canvas.create_line(left, bottom, right, bottom, fill="#9ca3af")
        self.canvas.create_line(left, top, left, bottom, fill="#9ca3af")
        self.canvas.create_text(
            (left + right) / 2,
            CANVAS_HEIGHT - 14,
            text="Screen position y (mm)",
            fill="#d1d5db",
        )

        if self.last_result is None:
            return

        screen_y = self.last_result.screen_y
        intensities = self.last_result.intensities
        y_min, y_max = screen_y[0], screen_y[-1]
        y_span = y_max - y_min

        wl_rgb = wavelength_nm_to_rgb(self._current_wavelength_nm)
        wl_hex = f"#{wl_rgb[0]:02x}{wl_rgb[1]:02x}{wl_rgb[2]:02x}"

        def to_x(y_val: float) -> float:
            return left + ((y_val - y_min) / y_span) * width

        self.canvas.create_text(
            left, bottom + 12, text=f"{y_min * 1e3:.0f}", fill="#9ca3af"
        )
        self.canvas.create_text(
            right, bottom + 12, text=f"{y_max * 1e3:.0f}", fill="#9ca3af"
        )

        max_intensity = max(intensities) if intensities else 0.0
        if self.show_photons_var.get() and self._hit_counts:
            max_count = max(self._hit_counts.values())
            bar_w = max(1.0, width / (len(screen_y) * 2.5))
            for y_val, count in self._hit_counts.items():
                cx = to_x(y_val)
                bar_h = (count / max_count) * height
                ratio = count / max_count
                bar_color = _scale_hex(wl_rgb, 0.25 + 0.75 * ratio)
                self.canvas.create_rectangle(
                    cx - bar_w,
                    bottom - bar_h,
                    cx + bar_w,
                    bottom,
                    fill=bar_color,
                    outline="",
                    tags="photons",
                )

        if self.show_wave_var.get() and max_intensity > 0:
            coords: list[float] = []
            for y_val, intensity in zip(screen_y, intensities):
                coords.extend(
                    (to_x(y_val), bottom - (intensity / max_intensity) * height)
                )
            self.canvas.create_line(
                *coords, fill=wl_hex, width=2, smooth=True, tags="wave"
            )

        if self.show_photons_var.get():
            mid_x = (left + right) / 2
            for progress, target_y, _ in self._in_flight:
                tx = to_x(target_y)
                px = mid_x + (tx - mid_x) * progress
                py = bottom - progress * (height * 0.75)
                self.canvas.create_oval(
                    px - 2.5, py - 2.5, px + 2.5, py + 2.5, fill=wl_hex, outline=""
                )


def main() -> None:
    """Launch the double-slit Tkinter GUI."""
    root = tk.Tk()
    DoubleSlitApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()