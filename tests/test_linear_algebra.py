import pytest

from math_engine.complex_num import ComplexNumber
from math_engine.linear_algebra import dot_product, mat_vec_mul, transpose


def test_dot_product() -> None:
    assert dot_product([1, 2, 3], [4, 5, 6]) == 32
    assert dot_product([1.5, -2.0], [2.0, 3.0]) == pytest.approx(-3.0)

    a = [ComplexNumber(1, 2), ComplexNumber(3, -1)]
    b = [ComplexNumber(2, 0), ComplexNumber(0, 1)]
    assert dot_product(a, b) == ComplexNumber(3, 7)

    with pytest.raises(ValueError):
        dot_product([], [])
    with pytest.raises(ValueError):
        dot_product([1, 2], [])
    with pytest.raises(ValueError):
        dot_product([1, 2], [1, 2, 3])


def test_mat_vec_mul() -> None:
    matrix = [[1, 2, 3], [4, 5, 6]]
    vector = [7, 8, 9]
    assert mat_vec_mul(matrix, vector) == [50, 122]

    with pytest.raises(ValueError):
        mat_vec_mul([], [1, 2])
    with pytest.raises(ValueError):
        mat_vec_mul([[]], [1])
    with pytest.raises(ValueError):
        mat_vec_mul([[1, 2], [3]], [1, 2])
    with pytest.raises(ValueError):
        mat_vec_mul([[1, 2], [3, 4]], [1, 2, 3])


def test_transpose() -> None:
    assert transpose([[1, 2, 3], [4, 5, 6]]) == [[1, 4], [2, 5], [3, 6]]
    assert transpose([[42]]) == [[42]]

    with pytest.raises(ValueError):
        transpose([])
    with pytest.raises(ValueError):
        transpose([[]])
    with pytest.raises(ValueError):
        transpose([[1, 2], [3]])