
import pytest

from physics.particles import sample_photon_hits


def test_sample_photon_hits_normal() -> None:
    screen_y = [-1.0, 0.0, 1.0]
    intensities = [0.0, 4.0, 0.0]
    hits = sample_photon_hits(screen_y, intensities, 10, seed=42)
    assert len(hits) == 10
    assert all(hit == 0.0 for hit in hits)


def test_sample_photon_hits_reproducible_with_seed() -> None:
    screen_y = [-1.0, 0.0, 1.0]
    intensities = [1.0, 2.0, 1.0]
    hits_a = sample_photon_hits(screen_y, intensities, 20, seed=123)
    hits_b = sample_photon_hits(screen_y, intensities, 20, seed=123)
    assert hits_a == hits_b


def test_empty_inputs_raise() -> None:
    with pytest.raises(ValueError):
        sample_photon_hits([], [1.0], 5)
    with pytest.raises(ValueError):
        sample_photon_hits([0.0], [], 5)


def test_mismatched_lengths_raise() -> None:
    with pytest.raises(ValueError):
        sample_photon_hits([0.0, 1.0], [1.0], 5)


def test_negative_intensity_raises() -> None:
    with pytest.raises(ValueError):
        sample_photon_hits([0.0, 1.0], [1.0, -0.1], 5)


def test_zero_total_intensity_raises() -> None:
    with pytest.raises(ValueError):
        sample_photon_hits([0.0, 1.0], [0.0, 0.0], 5)


def test_non_positive_num_photons_raises() -> None:
    with pytest.raises(ValueError):
        sample_photon_hits([0.0], [1.0], 0)
    with pytest.raises(ValueError):
        sample_photon_hits([0.0], [1.0], -3)
