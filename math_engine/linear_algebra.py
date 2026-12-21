"""Basic pure-Python linear algebra helpers."""


def dot_product(a, b):
    """Return the dot product of two non-empty equal-length vectors."""
    if not a or not b:
        raise ValueError("Vectors must not be empty.")
    if len(a) != len(b):
        raise ValueError("Vectors must have the same length.")
    total = a[0] * b[0]
    for x, y in zip(a[1:], b[1:]):
        total = total + x * y
    return total
De ce e foarte ușor de î

def mat_vec_mul(matrix, vector):
    """Multiply a non-empty rectangular matrix by a vector."""
    if not matrix or not vector:
        raise ValueError("Matrix and vector must not be empty.")
    cols = len(matrix[0])
    if cols == 0:
        raise ValueError("Matrix rows must not be empty.")
    if any(len(row) != cols for row in matrix):
        raise ValueError("All matrix rows must have the same length.")
    if cols != len(vector):
        raise ValueError("Matrix columns must match vector length.")
    return [dot_product(row, vector) for row in matrix]


def transpose(matrix):
    """Return the transpose of a non-empty rectangular matrix."""
    if not matrix or not matrix[0]:
        raise ValueError("Matrix must not be empty.")
    cols = len(matrix[0])
    if any(len(row) != cols for row in matrix):
        raise ValueError("All matrix rows must have the same length.")
    return [[row[j] for row in matrix] for j in range(cols)]
