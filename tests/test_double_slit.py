
import math

import pytest

from physics.double_slit import compute_intensity_pattern


def test_single_slit_intensity() -> None:
    d = 2.0
    result = compute_intensity_pattern([0.0], [0.0], d, 0.5)
    assert len(result) == 1
    assert result[0] == pytest.approx(1.0 / (d * d))


def test_two_slits_constructive_at_center() -> None:
    d = 1.0
    slit_y = 0.001
    r = math.hypot(d, slit_y)
    expected = (2.0 / r) ** 2
    result = compute_intensity_pattern([0.0], [-slit_y, slit_y], d, 0.0005)
    assert result[0] == pytest.approx(expected)


def test_two_slits_destructive_half_wavelength() -> None:
    wavelength = 0.5
    d = 1.0
    # Choose y so r2 - r1 = wavelength / 2 (with slits at 0 and 1.0, exact check via r)
    slit_positions = [0.0, 1.0]
    y = 0.0
    r1 = math.hypot(d, y - slit_positions[0])
    r2 = math.hypot(d, y - slit_positions[1])
    path_diff = r2 - r1
    # Set wavelength so path_diff is exactly half a wavelength
    half_wave = 2.0 * path_diff
    result = compute_intensity_pattern([y], slit_positions, d, half_wave)
    expected = (1.0 / r1 - 1.0 / r2) ** 2
    assert result[0] == pytest.approx(expected)


def test_empty_inputs_raise() -> None:
    with pytest.raises(ValueError):
        compute_intensity_pattern([], [0.0], 1.0, 0.5)
    with pytest.raises(ValueError):
        compute_intensity_pattern([0.0], [], 1.0, 0.5)


def test_non_positive_distance_raises() -> None:
    with pytest.raises(ValueError):
        compute_intensity_pattern([0.0], [0.0], 0.0, 0.5)
    with pytest.raises(ValueError):
        compute_intensity_pattern([0.0], [0.0], -1.0, 0.5)


def test_non_positive_wavelength_raises() -> None:
    with pytest.raises(ValueError):
        compute_intensity_pattern([0.0], [0.0], 1.0, 0.0)
    with pytest.raises(ValueError):
        compute_intensity_pattern([0.0], [0.0], 1.0, -0.5)
