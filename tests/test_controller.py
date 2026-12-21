
import pytest

from controller.controller import SimulationResult, run_simulation


def test_run_simulation_normal() -> None:
    screen_y = [-0.005, -0.0025, 0.0, 0.0025, 0.005]
    result = run_simulation(
        screen_y,
        slit_positions=[-5e-5, 5e-5],
        screen_distance=1.0,
        wavelength=5e-7,
        num_photons=50,
        seed=7,
    )
    assert isinstance(result, SimulationResult)
    assert result.screen_y == screen_y
    assert len(result.intensities) == len(screen_y)
    assert len(result.photon_hits) == 50
    assert all(hit in screen_y for hit in result.photon_hits)


def test_run_simulation_default_num_photons() -> None:
    result = run_simulation([0.0], [0.0], 1.0, 5e-7, seed=1)
    assert len(result.photon_hits) == 1000


def test_run_simulation_reproducible_with_seed() -> None:
    screen_y = [-0.005, 0.0, 0.005]
    r1 = run_simulation(screen_y, [-5e-5, 5e-5], 1.0, 5e-7, num_photons=30, seed=42)
    r2 = run_simulation(screen_y, [-5e-5, 5e-5], 1.0, 5e-7, num_photons=30, seed=42)
    assert r1 == r2


def test_empty_inputs_raise() -> None:
    with pytest.raises(ValueError):
        run_simulation([], [0.0], 1.0, 5e-7)
    with pytest.raises(ValueError):
        run_simulation([0.0], [], 1.0, 5e-7)


def test_non_positive_distance_raises() -> None:
    with pytest.raises(ValueError):
        run_simulation([0.0], [0.0], 0.0, 5e-7)
    with pytest.raises(ValueError):
        run_simulation([0.0], [0.0], -1.0, 5e-7)


def test_non_positive_wavelength_raises() -> None:
    with pytest.raises(ValueError):
        run_simulation([0.0], [0.0], 1.0, 0.0)
    with pytest.raises(ValueError):
        run_simulation([0.0], [0.0], 1.0, -5e-7)


def test_non_positive_num_photons_raises() -> None:
    with pytest.raises(ValueError):
        run_simulation([0.0], [0.0], 1.0, 5e-7, num_photons=0)
    with pytest.raises(ValueError):
        run_simulation([0.0], [0.0], 1.0, 5e-7, num_photons=-10)
