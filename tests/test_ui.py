import tkinter as tk

import pytest

from ui.app import (
    MAX_EMISSION_RATE,
    MAX_WAVELENGTH_NM,
    MIN_EMISSION_RATE,
    MIN_WAVELENGTH_NM,
    DoubleSlitApp,
    _scale_hex,
    build_screen_positions,
    parse_simulation_inputs,
    wavelength_nm_to_rgb,
)


@pytest.fixture
def tk_root():
    root = tk.Tk()
    root.withdraw()
    yield root
    root.destroy()


def test_build_screen_positions_valid() -> None:
    positions = build_screen_positions(half_width=0.01, count=5)
    assert positions == pytest.approx([-0.01, -0.005, 0.0, 0.005, 0.01])


def test_build_screen_positions_invalid_count() -> None:
    with pytest.raises(ValueError):
        build_screen_positions(count=1)


def test_parse_simulation_inputs_valid() -> None:
    wavelength_m, slits_m, distance_m, photons = parse_simulation_inputs(
        "500", "0.2", "1.5", "250"
    )
    assert wavelength_m == pytest.approx(5e-7)
    assert slits_m == pytest.approx([-1e-4, 1e-4])
    assert distance_m == pytest.approx(1.5)
    assert photons == 250


def test_parse_simulation_inputs_invalid_wavelength() -> None:
    with pytest.raises(ValueError, match="Wavelength"):
        parse_simulation_inputs("abc", "0.1", "1.0", "100")
    with pytest.raises(ValueError, match="Wavelength"):
        parse_simulation_inputs("0", "0.1", "1.0", "100")


def test_parse_simulation_inputs_invalid_slit_separation() -> None:
    with pytest.raises(ValueError, match="Slit separation"):
        parse_simulation_inputs("500", "xyz", "1.0", "100")
    with pytest.raises(ValueError, match="Slit separation"):
        parse_simulation_inputs("500", "-0.1", "1.0", "100")


def test_parse_simulation_inputs_invalid_screen_distance() -> None:
    with pytest.raises(ValueError, match="Screen distance"):
        parse_simulation_inputs("500", "0.1", "", "100")
    with pytest.raises(ValueError, match="Screen distance"):
        parse_simulation_inputs("500", "0.1", "0", "100")


def test_parse_simulation_inputs_invalid_photons() -> None:
    with pytest.raises(ValueError, match="photons"):
        parse_simulation_inputs("500", "0.1", "1.0", "12.5")
    with pytest.raises(ValueError, match="photons"):
        parse_simulation_inputs("500", "0.1", "1.0", "0")


def test_wavelength_nm_to_rgb_all_ranges_and_clamping() -> None:
    c_violet = wavelength_nm_to_rgb(400.0)
    c_blue_cyan = wavelength_nm_to_rgb(465.0)
    c_cyan_green = wavelength_nm_to_rgb(500.0)
    c_green_yellow = wavelength_nm_to_rgb(545.0)
    c_orange = wavelength_nm_to_rgb(610.0)
    c_red = wavelength_nm_to_rgb(720.0)

    assert c_violet[2] > c_violet[0] and c_violet[1] == 0
    assert c_blue_cyan[2] == 255 and c_blue_cyan[1] > 0
    assert c_cyan_green[1] == 255 and c_cyan_green[2] > 0
    assert c_green_yellow[1] == 255 and c_green_yellow[0] > 0
    assert c_orange[0] == 255 and c_orange[1] > 0
    assert c_red[0] > 0 and c_red[1] == 0 and c_red[2] == 0

    assert wavelength_nm_to_rgb(200.0) == wavelength_nm_to_rgb(MIN_WAVELENGTH_NM)
    assert wavelength_nm_to_rgb(900.0) == wavelength_nm_to_rgb(MAX_WAVELENGTH_NM)


def test_scale_hex_blending_and_clamping() -> None:
    assert _scale_hex((255, 0, 0), 0.0) == "#111827"
    assert _scale_hex((255, 0, 0), -1.0) == "#111827"
    assert _scale_hex((255, 0, 0), 1.0) == "#ff0000"
    assert _scale_hex((255, 0, 0), 2.0) == "#ff0000"


def test_app_initial_run_draws_wave_and_photons(tk_root: tk.Tk) -> None:
    app = DoubleSlitApp(tk_root)
    assert app.error_var.get() == ""
    assert app.last_result is not None
    assert len(app.canvas.find_withtag("wave")) == 1
    assert len(app.canvas.find_withtag("photons")) > 0


def test_app_invalid_input_sets_error_without_crashing(tk_root: tk.Tk) -> None:
    app = DoubleSlitApp(tk_root)
    app.wavelength_var.set("-100")
    ok = app.run()
    assert ok is False
    assert "Wavelength" in app.error_var.get()


def test_app_mode_toggles_redraw_canvas(tk_root: tk.Tk) -> None:
    app = DoubleSlitApp(tk_root)

    app.show_wave_var.set(False)
    app.show_photons_var.set(True)
    app.redraw()
    assert len(app.canvas.find_withtag("wave")) == 0
    assert len(app.canvas.find_withtag("photons")) > 0

    app.show_wave_var.set(True)
    app.show_photons_var.set(False)
    app.redraw()
    assert len(app.canvas.find_withtag("wave")) == 1
    assert len(app.canvas.find_withtag("photons")) == 0


def test_app_intensity_and_wavelength_controls(tk_root: tk.Tk) -> None:
    app = DoubleSlitApp(tk_root)

    app._change_intensity(100)
    assert app.emission_rate == MAX_EMISSION_RATE
    app._change_intensity(-100)
    assert app.emission_rate == MIN_EMISSION_RATE

    app._change_wavelength(10.0)
    assert float(app.wavelength_var.get()) == pytest.approx(510.0)

    app.wavelength_var.set("not-a-number")
    app._change_wavelength(-10.0)
    assert float(app.wavelength_var.get()) == pytest.approx(490.0)


def test_app_pause_reset_and_tick(tk_root: tk.Tk) -> None:
    app = DoubleSlitApp(tk_root)

    app.toggle_pause()
    assert app.paused is True
    assert app.pause_btn.cget("text") == "Resume"

    app._tick()
    assert app._in_flight == []

    app.toggle_pause()
    assert app.paused is False
    assert app.pause_btn.cget("text") == "Pause"

    app._tick()
    assert len(app._in_flight) == app.emission_rate

    app.reset_hits()
    assert app._hit_counts == {}
    assert app._in_flight == []