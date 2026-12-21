"""Simple double-slit interference demo."""

from physics.double_slit import compute_intensity_pattern


def main() -> None:
    """Run a small two-slit example and print intensity at each screen position."""
    slit_positions = [-5e-5, 5e-5]
    screen_distance = 1.0
    wavelength = 5e-7
    screen_y = [-0.005, -0.0025, 0.0, 0.0025, 0.005]

    intensities = compute_intensity_pattern(
        screen_y, slit_positions, screen_distance, wavelength
    )

    for y, intensity in zip(screen_y, intensities):
        print(f"y = {y:+.4f} m -> intensity = {intensity:.6f}")


if __name__ == "__main__":
    main()
