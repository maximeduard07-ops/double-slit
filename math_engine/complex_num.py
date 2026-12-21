"""Immutable complex number value object."""

from __future__ import annotations

from dataclasses import dataclass
import math


@dataclass(frozen=True)
class ComplexNumber:
    """Represents an immutable complex number ``re + im*i``.

    Attributes:
        re: Real component of the complex number.
        im: Imaginary component of the complex number. Defaults to ``0.0``.
    """

    re: float
    im: float = 0.0

    def __post_init__(self) -> None:
        """Validate that both components are real numbers and not booleans."""
        for name, value in (("re", self.re), ("im", self.im)):
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise TypeError(
                    f"{name} must be an int or float (not bool), got {type(value).__name__}"
                )
        object.__setattr__(self, "re", float(self.re))
        object.__setattr__(self, "im", float(self.im))

    def conjugate(self) -> ComplexNumber:
        """Return the complex conjugate ``re - im*i``."""
        return ComplexNumber(self.re, -self.im)

    def norm_squared(self) -> float:
        """Return the squared magnitude ``re^2 + im^2``."""
        return self.re * self.re + self.im * self.im

    def magnitude(self) -> float:
        """Return the Euclidean magnitude ``sqrt(re^2 + im^2)``."""
        return math.hypot(self.re, self.im)
