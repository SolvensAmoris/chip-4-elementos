"""Operadores discretos deterministas para EXP-003.

El módulo usa únicamente la biblioteca estándar de Python. No representa aún
un dispositivo acústico ni un modelo físico calibrado.
"""
from __future__ import annotations

from math import sqrt
from typing import Sequence

Grid = tuple[tuple[float, ...], ...]


def as_grid(values: Sequence[Sequence[float]]) -> Grid:
    """Valida y convierte una matriz cuadrada a una representación inmutable."""
    if not values or any(len(row) != len(values) for row in values):
        raise ValueError("La matriz debe ser cuadrada y no vacía.")
    grid = tuple(tuple(float(value) for value in row) for row in values)
    return grid


def diffuse(grid: Grid, alpha: float = 0.1) -> Grid:
    """Un paso de difusión 4-neighbor; frontera fija en cero."""
    if not 0.0 <= alpha <= 0.25:
        raise ValueError("alpha debe estar en [0, 0.25] para este esquema.")
    n = len(grid)
    out = [[0.0] * n for _ in range(n)]
    for y in range(1, n - 1):
        for x in range(1, n - 1):
            center = grid[y][x]
            laplacian = (
                grid[y - 1][x] + grid[y + 1][x]
                + grid[y][x - 1] + grid[y][x + 1]
                - 4.0 * center
            )
            out[y][x] = center + alpha * laplacian
    return tuple(tuple(row) for row in out)


def drift_right(grid: Grid, fraction: float = 0.1) -> Grid:
    """Traslada una fracción a la derecha; no hay envoltura por los bordes."""
    if not 0.0 <= fraction <= 1.0:
        raise ValueError("fraction debe estar en [0, 1].")
    n = len(grid)
    out = [[0.0] * n for _ in range(n)]
    for y in range(n):
        for x in range(n):
            incoming = grid[y][x - 1] if x > 0 else 0.0
            out[y][x] = (1.0 - fraction) * grid[y][x] + fraction * incoming
    return tuple(tuple(row) for row in out)


def rotate_180(grid: Grid) -> Grid:
    """Rotación de 180 grados, equivalente a invertir filas y columnas."""
    return tuple(tuple(reversed(row)) for row in reversed(grid))


def composite(grid: Grid, alpha: float = 0.1, fraction: float = 0.1) -> Grid:
    """Operador D: primero difusión isotrópica, después deriva a la derecha."""
    return drift_right(diffuse(grid, alpha), fraction)


def compare(a: Grid, b: Grid) -> dict[str, float]:
    """Métricas de diferencia element-wise entre matrices de igual tamaño."""
    if len(a) != len(b) or any(len(x) != len(y) for x, y in zip(a, b)):
        raise ValueError("Las matrices deben tener dimensiones iguales.")
    differences = [abs(x - y) for ra, rb in zip(a, b) for x, y in zip(ra, rb)]
    return {
        "max_abs": max(differences, default=0.0),
        "l1": sum(differences),
        "l2": sqrt(sum(value * value for value in differences)),
        "mass_a": sum(sum(row) for row in a),
        "mass_b": sum(sum(row) for row in b),
    }


def exp003(initial: Grid, alpha: float = 0.1, fraction: float = 0.1) -> dict[str, object]:
    """Compara X=R180(D(A)) con Y=D(R180(A))."""
    x = rotate_180(composite(initial, alpha, fraction))
    y = composite(rotate_180(initial), alpha, fraction)
    return {"x": x, "y": y, "metrics": compare(x, y)}
