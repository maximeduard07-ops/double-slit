import math
import pytest

from math_engine.complex_num import ComplexNumber


def test_init_and_validation():
    z = ComplexNumber(3)
    assert z.re == 3.0
    assert z.im == 0.0

    z2 = ComplexNumber(1.5, -2.5)
    assert z2.re == 1.5
    assert z2.im == -2.5

    with pytest.raises(TypeError):
        ComplexNumber(True)
    with pytest.raises(TypeError):
        ComplexNumber(1, "bad")


def test_from_polar():
    z = ComplexNumber.from_polar(2, math.pi / 2)
    assert z.re == pytest.approx(0.0, abs=1e-12)
    assert z.im == pytest.approx(2.0)

    with pytest.raises(ValueError):
        ComplexNumber.from_polar(-1, 0)
    with pytest.raises(TypeError):
        ComplexNumber.from_polar("bad", 0)


def test_add_sub_mul():
    a = ComplexNumber(1, 2)
    b = ComplexNumber(3, 4)

    assert a + b == ComplexNumber(4, 6)
    assert a + 2 == ComplexNumber(3, 2)

    assert a - b == ComplexNumber(-2, -2)
    assert a - 2 == ComplexNumber(-1, 2)

    assert a * b == ComplexNumber(-5, 10)
    assert a * 2 == ComplexNumber(2, 4)

    with pytest.raises(TypeError):
        _ = a + "bad"


def test_conjugate_norm_and_magnitude():
    z = ComplexNumber(3, 4)
    assert z.conjugate() == ComplexNumber(3, -4)
    assert z.norm_squared() == pytest.approx(25.0)
    assert z.magnitude() == pytest.approx(5.0)