
from __future__ import annotations

from dataclasses import dataclass
import math


def _to_number(value: object) -> float:
    """Convert int/float (excluding bool) to float."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError("Expected int or float, not bool")
    return float(value)


def _as_complex(other: object) -> ComplexNumber:
    """Convert ComplexNumber, int, or float to ComplexNumber."""
    if isinstance(other, ComplexNumber):
        return other
    return ComplexNumber(_to_number(other), 0.0)


@dataclass(frozen=True)
class ComplexNumber:
    """Immutable complex number z = re + im*i."""

    re: float
    im: float = 0.0

    def __post_init__(self) -> None:
        object.__setattr__(self, "re", _to_number(self.re))
        object.__setattr__(self, "im", _to_number(self.im))

    @staticmethod
    def from_polar(magnitude: float, phase: float) -> ComplexNumber:
        """Create complex number from polar coordinates."""
        r = _to_number(magnitude)
        theta = _to_number(phase)
        if r < 0:
            raise ValueError("Magnitude must be non-negative")
        return ComplexNumber(r * math.cos(theta), r * math.sin(theta))

    def __add__(self, other: ComplexNumber | int | float) -> ComplexNumber:
        rhs = _as_complex(other)
        return ComplexNumber(self.re + rhs.re, self.im + rhs.im)

    def __sub__(self, other: ComplexNumber | int | float) -> ComplexNumber:
        rhs = _as_complex(other)
        return ComplexNumber(self.re - rhs.re, self.im - rhs.im)

    def __mul__(self, other: ComplexNumber | int | float) -> ComplexNumber:
        rhs = _as_complex(other)
        return ComplexNumber(
            self.re * rhs.re - self.im * rhs.im,
            self.re * rhs.im + self.im * rhs.re,
        )

    def conjugate(self) -> ComplexNumber:
        """Return complex conjugate."""
        return ComplexNumber(self.re, -self.im)

    def norm_squared(self) -> float:
        """Return re^2 + im^2."""
        return self.re * self.re + self.im * self.im

    def magnitude(self) -> float:
        """Return sqrt(re^2 + im^2)."""
        return math.hypot(self.re, self.im)