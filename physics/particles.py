import random


def sample_photon_hits(screen_y, intensities, num_photons, seed=None):
    """Sample photon hit positions on the screen weighted by intensity."""
    if num_photons <= 0:
        raise ValueError("num_photons must be positive.")
    if not screen_y or not intensities:
        raise ValueError("screen_y and intensities must not be empty.")
    if len(screen_y) != len(intensities):
        raise ValueError("screen_y and intensities must have the same length.")
    if any(value < 0 for value in intensities):
        raise ValueError("intensities must not contain negative values.")

    total_intensity = sum(intensities)
    if total_intensity <= 0:
        raise ValueError("sum of intensities must be positive.")

    probabilities = [value / total_intensity for value in intensities]
    return random.Random(seed).choices(screen_y, weights=probabilities, k=num_photons)