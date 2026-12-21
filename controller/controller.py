
from dataclasses import dataclass

from physics.double_slit import compute_intensity_pattern
from physics.particles import sample_photon_hits


@dataclass(frozen=True)
class SimulationResult:
    """Output of a double-slit simulation run."""

    screen_y: list[float]
    intensities: list[float]
    photon_hits: list[float]


def run_simulation(
    screen_y,
    slit_positions,
    screen_distance,
    wavelength,
    num_photons=1000,
    seed=None,
):
    """Run the double-slit simulation and return intensity and photon hits."""
    if not screen_y or not slit_positions:
        raise ValueError("screen_y and slit_positions must not be empty.")
    if screen_distance <= 0:
        raise ValueError("screen_distance must be positive.")
    if wavelength <= 0:
        raise ValueError("wavelength must be positive.")
    if num_photons <= 0:
        raise ValueError("num_photons must be positive.")

    intensities = compute_intensity_pattern(
        screen_y, slit_positions, screen_distance, wavelength
    )
    photon_hits = sample_photon_hits(
        screen_y, intensities, num_photons, seed=seed
    )
    return SimulationResult(
        screen_y=list(screen_y),
        intensities=intensities,
        photon_hits=photon_hits,
    )
