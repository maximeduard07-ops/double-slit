
import math

from math_engine.complex_num import ComplexNumber


def compute_intensity_pattern(screen_y, slit_positions, screen_distance, wavelength):
    """Compute intensity at each screen position from coherent point slits."""
    if not screen_y or not slit_positions:
        raise ValueError("screen_y and slit_positions must not be empty.")
    if screen_distance <= 0:
        raise ValueError("screen_distance must be positive.")
    if wavelength <= 0:
        raise ValueError("wavelength must be positive.")

    amplitudes = []
    for y in screen_y:
        total = ComplexNumber(0.0, 0.0)
        for slit_y in slit_positions:
            r = math.hypot(screen_distance, y - slit_y)
            phase = 2.0 * math.pi * r / wavelength
            total = total + ComplexNumber.from_polar(1.0 / r, phase)
        amplitudes.append(total)

    return [amp.norm_squared() for amp in amplitudes]
