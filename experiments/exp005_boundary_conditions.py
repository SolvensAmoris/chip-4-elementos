#!/usr/bin/env python3
"""EXP-005: sensibilidad del resultado a las condiciones de frontera."""
from __future__ import annotations

import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))

from chip4_elements.operators import Grid, as_grid  # noqa: E402
from experiments.exp004_state_evolution import initial_field  # noqa: E402

BOUNDARIES = ("open", "reflect", "periodic")


def diffuse_boundary(grid: Grid, alpha: float = 0.1,
                    boundary: str = "open") -> Grid:
    """Difusión 4-neighbor con frontera abierta, reflectiva o periódica.

    open: celdas de borde fijas en cero, como EXP-003.
    reflect: vecino exterior igual al valor de la celda (no-flujo).
    periodic: vecino exterior tomado del lado opuesto.
    """
    if boundary not in BOUNDARIES:
        raise ValueError(f"boundary debe ser uno de {BOUNDARIES}")
    if not 0 <= alpha <= 0.25:
        raise ValueError("alpha debe estar en [0, 0.25]")
    n = len(grid)
    out = [[0.0] * n for _ in range(n)]
    for y in range(n):
        for x in range(n):
            if boundary == "open" and (x == 0 or y == 0 or x == n-1 or y == n-1):
                continue
            center = grid[y][x]
            if boundary == "periodic":
                up, down = grid[(y-1) % n][x], grid[(y+1) % n][x]
                left, right = grid[y][(x-1) % n], grid[y][(x+1) % n]
            else:
                up = grid[y-1][x] if y > 0 else center
                down = grid[y+1][x] if y < n-1 else center
                left = grid[y][x-1] if x > 0 else center
                right = grid[y][x+1] if x < n-1 else center
            out[y][x] = center + alpha * (up + down + left + right - 4*center)
    return tuple(tuple(row) for row in out)


def drift_boundary(grid: Grid, fraction: float = 0.1,
                  boundary: str = "open") -> Grid:
    """Deriva derecha: abierta pierde por el borde; reflect conserva; periodic envuelve."""
    if boundary not in BOUNDARIES:
        raise ValueError(f"boundary debe ser uno de {BOUNDARIES}")
    if not 0 <= fraction <= 1:
        raise ValueError("fraction debe estar en [0, 1]")
    n = len(grid)
    out = [[0.0] * n for _ in range(n)]
    for y, row in enumerate(grid):
        for x, value in enumerate(row):
            incoming = row[x-1] if x > 0 else (row[-1] if boundary == "periodic" else 0.0)
            out[y][x] = (1-fraction)*value + fraction*incoming
        if boundary == "reflect" and n:
            # La fracción que saldría por la derecha permanece en la última celda.
            out[y][-1] += fraction * row[-1]
    return tuple(tuple(row) for row in out)


def step(grid: Grid, alpha: float = 0.1, drift: float = 0.1,
         boundary: str = "open") -> Grid:
    return drift_boundary(diffuse_boundary(grid, alpha, boundary), drift, boundary)


def total_mass(grid: Grid) -> float:
    return sum(sum(row) for row in grid)


def run(size: int = 31, steps: int = 50) -> list[dict[str, float | int | str]]:
    """Ejecuta cada condición desde el mismo campo inicial."""
    initial = initial_field(size)
    initial_mass = total_mass(initial)
    records = []
    for boundary in BOUNDARIES:
        state = initial
        for t in range(steps + 1):
            mass = total_mass(state)
            records.append({
                "boundary": boundary,
                "step": t,
                "mass": mass,
                "mass_fraction": mass / initial_mass if initial_mass else 0.0,
            })
            if t < steps:
                state = step(state, boundary=boundary)
    return records


def main() -> None:
    output = ROOT / "artifacts" / "exp005" / "boundary_metrics.csv"
    output.parent.mkdir(parents=True, exist_ok=True)
    records = run()
    with output.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(records[0]))
        writer.writeheader()
        writer.writerows(records)
    print(f"EXP-005: {len(records)} registros")
    for boundary in BOUNDARIES:
        final = next(r for r in records if r["boundary"] == boundary and r["step"] == 50)
        print(f"{boundary}: masa final={final['mass']:.6f} "
              f"({final['mass_fraction']:.3%} de la inicial)")
    print(f"CSV: {output}")


if __name__ == "__main__":
    main()
