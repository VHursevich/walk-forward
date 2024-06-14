"""Maintain X'X and X'y as target dates become observable."""

from math import fsum, sqrt


def dot(a, b):
    return fsum(x * y for x, y in zip(a, b, strict=True))


def solve(matrix, vector):
    """Cholesky solve for a symmetric positive definite system."""
    n = len(vector)
    lower = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i + 1):
            value = matrix[i][j] - dot(lower[i][:j], lower[j][:j])
            lower[i][j] = sqrt(value) if i == j else value / lower[j][j]
    z = []
    for i, row in enumerate(lower):
        z.append((vector[i] - dot(row[:i], z)) / row[i])
    solution = [0.0] * n
    for i in range(n - 1, -1, -1):
        correction = fsum(lower[j][i] * solution[j] for j in range(i + 1, n))
        solution[i] = (z[i] - correction) / lower[i][i]
    return solution


class Ridge:
    def __init__(self, width, penalty):
        if width < 1 or penalty <= 0:
            raise ValueError("positive feature count and penalty required")
        self.matrix = [
            [penalty if i == j and i else 0.0 for i in range(width)]
            for j in range(width)
        ]
        self.vector = [0.0] * width
        self.count = 0

    def observe(self, x, y):
        if len(x) != len(self.vector):
            raise ValueError("feature count changed")
        for i, v in enumerate(x):
            self.vector[i] += v * y
            for j, w in enumerate(x):
                self.matrix[i][j] += v * w
        self.count += 1

    def predict(self, x):
        if not self.count:
            raise ValueError("fit on earlier observations first")
        return dot(solve(self.matrix, self.vector), x)
