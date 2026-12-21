"""Tests for math_engine.complex_num.ComplexNumber."""

from dataclasses import FrozenInstanceError
import math

import pytest

from math_engine.complex_num import ComplexNumber


class TestConstructionAndImmutability:
    def test_defaults_and_float_coercion(self) -> None:
        z = ComplexNumber(3)
        assert z.re == 3.0
        assert z.im == 0.0
        assert isinstance(z.re, float)
        assert isinstance(z.im, float)

    def test_positional_and_keyword_args(self) -> None:
        z1 = ComplexNumber(1.5, -2.5)
        z2 = ComplexNumber(re=1.5, im=-2.5)
        assert z1 == z2

    def test_immutable(self) -> None:
        z = ComplexNumber(1.0, 2.0)
        with pytest.raises(FrozenInstanceError):
            z.re = 3.0  # type: ignore[misc]
        with pytest.raises(FrozenInstanceError):
            z.im = 4.0  # type: ignore[misc]


class TestValidation:
    @pytest.mark.parametrize("bad_value", [True, False, "1.0", None, 1 + 2j, [1], {}])
    def test_rejects_invalid_re(self, bad_value: object) -> None:
        with pytest.raises(TypeError, match="re must be an int or float"):
            ComplexNumber(bad_value)  # type: ignore[arg-type]

    @pytest.mark.parametrize("bad_value", [True, False, "2.0", None, 1 + 2j, [2], {}])
    def test_rejects_invalid_im(self, bad_value: object) -> None:
        with pytest.raises(TypeError, match="im must be an int or float"):
            ComplexNumber(1.0, bad_value)  # type: ignore[arg-type]


class TestMethods:
    def test_conjugate(self) -> None:
        assert ComplexNumber(3.0, 4.0).conjugate() == ComplexNumber(3.0, -4.0)
        assert ComplexNumber(3.0, -4.0).conjugate() == ComplexNumber(3.0, 4.0)
        assert ComplexNumber(5.0, 0.0).conjugate() == ComplexNumber(5.0, 0.0)
        assert ComplexNumber(0.0, 0.0).conjugate() == ComplexNumber(0.0, 0.0)

    def test_norm_squared(self) -> None:
        assert ComplexNumber(3.0, 4.0).norm_squared() == pytest.approx(25.0)
        assert ComplexNumber(-3.0, -4.0).norm_squared() == pytest.approx(25.0)
        assert ComplexNumber(0.0, 0.0).norm_squared() == 0.0

    def test_magnitude(self) -> None:
        assert ComplexNumber(3.0, 4.0).magnitude() == pytest.approx(5.0)
        assert ComplexNumber(-3.0, 4.0).magnitude() == pytest.approx(5.0)
        assert ComplexNumber(0.0, 0.0).magnitude() == 0.0
        assert ComplexNumber(1e200, 1e200).magnitude() == pytest.approx(
            math.hypot(1e200, 1e200)
        )
