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


def test_build_screen_positions() -> None:
    positions = build_screen_positions(half_width=0.01, count=5)
    assert positions == pytest.approx([-0.01, -0.005, 0.0, 0.005, 0.01])

    with pytest.raises(ValueError):
        build_screen_positions(count=1)


def test_parse_simulation_inputs_valid() -> None:
    wl_m, slits_m, dist_m, photons = parse_simulation_inputs("500", "0.2", "1.5", "250")
    assert wl_m == pytest.approx(5e-7)
    assert slits_m == pytest.approx([-1e-4, 1e-4])
    assert dist_m == pytest.approx(1.5)
    assert photons == 250


def test_parse_simulation_inputs_invalid() -> None:
    with pytest.raises(ValueError, match="Wavelength"):
        parse_simulation_inputs("abc", "0.1", "1.0", "100")
    with pytest.raises(ValueError, match="Wavelength"):
        parse_simulation_inputs("0", "0.1", "1.0", "100")

    with pytest.raises(ValueError, match="Slit separation"):
        parse_simulation_inputs("500", "xyz", "1.0", "100")
    with pytest.raises(ValueError, match="Slit separation"):
        parse_simulation_inputs("500", "-0.1", "1.0", "100")

    with pytest.raises(ValueError, match="Screen distance"):
        parse_simulation_inputs("500", "0.1", "", "100")
    with pytest.raises(ValueError, match="Screen distance"):
        parse_simulation_inputs("500", "0.1", "0", "100")

    with pytest.raises(ValueError, match="photons"):
        parse_simulation_inputs("500", "0.1", "1.0", "12.5")
    with pytest.raises(ValueError, match="photons"):
        parse_simulation_inputs("500", "0.1", "1.0", "0")


def test_wavelength_to_rgb() -> None:
    assert wavelength_nm_to_rgb(400.0)[2] > wavelength_nm_to_rgb(400.0)[0]
    assert wavelength_nm_to_rgb(465.0)[2] == 255
    assert wavelength_nm_to_rgb(500.0)[1] == 255
    assert wavelength_nm_to_rgb(545.0)[1] == 255
    assert wavelength_nm_to_rgb(610.0)[0] == 255
    assert wavelength_nm_to_rgb(720.0)[0] > 0
    assert wavelength_nm_to_rgb(200.0) == wavelength_nm_to_rgb(MIN_WAVELENGTH_NM)
    assert wavelength_nm_to_rgb(900.0) == wavelength_nm_to_rgb(MAX_WAVELENGTH_NM)


def test_scale_hex() -> None:
    assert _scale_hex((255, 0, 0), 0.0) == "#111827"
    assert _scale_hex((255, 0, 0), -1.0) == "#111827"
    assert _scale_hex((255, 0, 0), 1.0) == "#ff0000"
    assert _scale_hex((255, 0, 0), 2.0) == "#ff0000"


def test_app_initial_run_and_invalid_input(tk_root: tk.Tk) -> None:
    app = DoubleSlitApp(tk_root)
    assert app.error_var.get() == ""
    assert app.last_result is not None
    assert len(app.canvas.find_withtag("wave")) == 1
    assert len(app.canvas.find_withtag("photons")) > 0

    app.wavelength_var.set("-100")
    assert app.run() is False
    assert "Wavelength" in app.error_var.get()


def test_app_validation_errors(tk_root: tk.Tk) -> None:
    app = DoubleSlitApp(tk_root)

    app.slit_sep_var.set("-1")
    assert app.run() is False
    assert "Slit separation" in app.error_var.get()

    app.slit_sep_var.set("0.10")
    app.distance_var.set("0")
    assert app.run() is False
    assert "Screen distance" in app.error_var.get()

    app.distance_var.set("1.00")
    app.photons_var.set("0")
    assert app.run() is False
    assert "photons" in app.error_var.get()

    app.photons_var.set("100")
    assert app.run() is True


def test_app_mode_toggles(tk_root: tk.Tk) -> None:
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


def test_app_intensity_wavelength_and_pause(tk_root: tk.Tk) -> None:
    app = DoubleSlitApp(tk_root)

    app._change_intensity(100)
    assert app.emission_rate == MAX_EMISSION_RATE
    app._change_intensity(-100)
    assert app.emission_rate == MIN_EMISSION_RATE

    app._change_wavelength(10.0)
    assert float(app.wavelength_var.get()) == pytest.approx(510.0)

    app.wavelength_var.set("invalid")
    app._change_wavelength(-10.0)
    assert float(app.wavelength_var.get()) == pytest.approx(490.0)

    app.toggle_pause()
    assert app.paused is True
    assert app.pause_btn.cget("text") == "Resume"

    app.toggle_pause()
    assert app.paused is False
    assert app.pause_btn.cget("text") == "Pause"


def test_app_sliders_and_wavelength_limits(tk_root: tk.Tk) -> None:
    app = DoubleSlitApp(tk_root)
    panel = tk.Frame(tk_root)

    bad_var = tk.StringVar(value="nu_e_numar")
    scale = app._add_param_row(panel, 0, "Test:", bad_var, 10.0, 100.0, 1.0)
    assert float(scale.get()) == pytest.approx(10.0)

    scale.set(55.4)
    tk_root.update_idletasks()
    assert bad_var.get() == "55"

    int_var = tk.StringVar(value="100")
    int_scale = app._add_param_row(
        panel, 1, "Int:", int_var, 50.0, 500.0, 50.0, is_int=True
    )
    int_scale.set(175.0)
    tk_root.update_idletasks()
    assert int_var.get() == "200"

    app._change_wavelength(1000.0)
    assert float(app.wavelength_var.get()) == pytest.approx(MAX_WAVELENGTH_NM)
    app._change_wavelength(-1000.0)
    assert float(app.wavelength_var.get()) == pytest.approx(MIN_WAVELENGTH_NM)

def test_app_keyboard(tk_root: tk.Tk) -> None:
    app = DoubleSlitApp(tk_root)

    start_rate = app.emission_rate
    app._change_intensity(1)
    assert app.emission_rate >= start_rate

    app._change_intensity(-1)
    assert app.emission_rate >= MIN_EMISSION_RATE

    start_wl = float(app.wavelength_var.get())
    app._change_wavelength(10.0)
    assert float(app.wavelength_var.get()) >= start_wl

    app._change_wavelength(-10.0)
    assert float(app.wavelength_var.get()) <= MAX_WAVELENGTH_NM

    app.toggle_pause()
    assert app.paused is True

    app._hit_counts[0.0] = 3
    app.reset_hits()
    assert app._hit_counts == {}
def test_app_tick_and_reset(tk_root: tk.Tk) -> None:
    app = DoubleSlitApp(tk_root)

    app.paused = True
    app._tick()
    assert app._in_flight == []

    app.paused = False
    app._tick()
    assert len(app._in_flight) == app.emission_rate

    app.reset_hits()
    assert app._hit_counts == {}
    assert app._in_flight == []


def test_app_empty_result_and_in_flight_photons(tk_root: tk.Tk) -> None:
    app = DoubleSlitApp(tk_root)
    saved_result = app.last_result

    app.last_result = None
    app.redraw()
    assert len(app.canvas.find_all()) > 0

    assert saved_result is not None
    app.last_result = type(saved_result)(
        screen_y=saved_result.screen_y,
        intensities=[0.0 for _ in saved_result.intensities],
        photon_hits=[],
    )
    app.paused = False
    app._in_flight = [[0.95, 0.0, 0.1], [0.2, 0.0, 0.1]]
    app._tick()
    app.redraw()
    assert app._hit_counts.get(0.0, 0) >= 1
    assert len(app._in_flight) == 1


def test_app_slider_and_wavelength_edge_cases(tk_root: tk.Tk) -> None:
    app = DoubleSlitApp(tk_root)
    panel = tk.Frame(tk_root)

    invalid_var = tk.StringVar(value="not_a_number")
    scale = app._add_param_row(panel, 0, "Param:", invalid_var, 10.0, 100.0, 1.0)
    assert float(scale.get()) == pytest.approx(10.0)

    app.wavelength_var.set("invalid")
    app._change_wavelength(1000.0)
    assert float(app.wavelength_var.get()) == pytest.approx(MAX_WAVELENGTH_NM)

    app._change_wavelength(-1000.0)
    assert float(app.wavelength_var.get()) == pytest.approx(MIN_WAVELENGTH_NM)


def test_app_redraw_and_tick_edge_cases(tk_root: tk.Tk) -> None:
    app = DoubleSlitApp(tk_root)
    saved_result = app.last_result

    app.last_result = None
    app.redraw()
    assert len(app.canvas.find_all()) > 0

    assert saved_result is not None
    app.last_result = type(saved_result)(
        screen_y=saved_result.screen_y,
        intensities=[0.0 for _ in saved_result.intensities],
        photon_hits=[],
    )
    app.paused = False
    app._in_flight = [[0.95, 0.0, 0.1], [0.2, 0.0, 0.1]]
    app._tick()
    app.redraw()
    assert app._hit_counts.get(0.0, 0) >= 1
    assert len(app._in_flight) == 1