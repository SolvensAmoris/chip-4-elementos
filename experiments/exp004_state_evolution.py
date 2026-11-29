#!/usr/bin/env python3
"""EXP-004: evolución temporal y visualización de un campo discreto.

Genera una hoja SVG con snapshots y un CSV de métricas. Solo biblioteca estándar.
No es un modelo calibrado de un dispositivo físico.
"""
from __future__ import annotations

import csv
import math
import os
import sys
from pathlib import Path
from typing import Iterable

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from chip4_elements.operators import Grid, as_grid, composite  # noqa: E402

DEFAULT_STEPS = 50
SNAPSHOT_STEPS = (0, 1, 5, 10, 25, 50)


def initial_field(size: int = 31) -> Grid:
    """Campo sintético asimétrico formado por dos gaussianas."""
    if size < 5:
        raise ValueError("size debe ser >= 5")
    center = (size - 1) / 2
    rows = []
    for y in range(size):
        row = []
        for x in range(size):
            g1 = math.exp(-(((x - center + 4) ** 2) + ((y - center + 2) ** 2)) / 18)
            g2 = 0.65 * math.exp(-(((x - center - 5) ** 2) + ((y - center - 3) ** 2)) / 8)
            row.append(g1 + g2)
        rows.append(row)
    return as_grid(rows)


def field_metrics(grid: Grid, step: int) -> dict[str, float | int]:
    """Métricas agregadas; centroide ponderado si la masa es positiva."""
    mass = sum(sum(row) for row in grid)
    peak = max((value for row in grid for value in row), default=0.0)
    if mass > 0:
        cx = sum(x * value for y, row in enumerate(grid)
                 for x, value in enumerate(row)) / mass
        cy = sum(y * value for y, row in enumerate(grid)
                 for x, value in enumerate(row)) / mass
    else:
        cx = cy = 0.0
    return {"step": step, "mass": mass, "peak": peak,
            "centroid_x": cx, "centroid_y": cy}


def simulate(initial: Grid, steps: int = DEFAULT_STEPS,
             snapshot_steps: Iterable[int] = SNAPSHOT_STEPS,
             alpha: float = 0.1, drift: float = 0.1
             ) -> tuple[dict[int, Grid], list[dict[str, float | int]]]:
    """Evoluciona con D=drift(diffusion(field)); registra métricas por paso."""
    if steps < 0:
        raise ValueError("steps debe ser >= 0")
    requested = set(snapshot_steps)
    if any(step < 0 or step > steps for step in requested):
        raise ValueError("snapshot_steps debe estar entre 0 y steps")
    state = initial
    snapshots = {0: state} if 0 in requested else {}
    rows = [field_metrics(state, 0)]
    for step in range(1, steps + 1):
        state = composite(state, alpha=alpha, fraction=drift)
        rows.append(field_metrics(state, step))
        if step in requested:
            snapshots[step] = state
    return snapshots, rows


def _shade(value: float, maximum: float) -> str:
    intensity = 255 if maximum <= 0 else int(255 * max(0.0, min(1.0, value / maximum)))
    return f"rgb({intensity},{intensity},{intensity})"


def write_svg(snapshots: dict[int, Grid], path: Path, cell: int = 10) -> None:
    """Escribe una hoja de calor SVG con escala común entre snapshots."""
    if not snapshots:
        raise ValueError("Se requiere al menos un snapshot")
    size = len(next(iter(snapshots.values())))
    maximum = max((v for grid in snapshots.values() for row in grid for v in row), default=0)
    panel_w = size * cell
    gap, top = 24, 38
    width = len(snapshots) * panel_w + (len(snapshots) - 1) * gap + 24
    height = size * cell + top + 24
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
             '<rect width="100%" height="100%" fill="#20242b"/>',
             '<g font-family="sans-serif" font-size="14" fill="#ffffff">']
    for index, (step, grid) in enumerate(sorted(snapshots.items())):
        x0 = 12 + index * (panel_w + gap)
        parts.append(f'<text x="{x0}" y="22">Paso {step}</text>')
        for y, row in enumerate(grid):
            for x, value in enumerate(row):
                parts.append(f'<rect x="{x0 + x * cell}" y="{top + y * cell}" width="{cell}" height="{cell}" fill="{_shade(value, maximum)}"/>')
    parts.extend(["</g>", "</svg>"])
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(parts), encoding="utf-8")


def write_csv(rows: list[dict[str, float | int]], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    output = ROOT / "artifacts" / "exp004"
    snapshots, rows = simulate(initial_field(), DEFAULT_STEPS, SNAPSHOT_STEPS)
    write_svg(snapshots, output / "evolution.svg")
    write_csv(rows, output / "metrics.csv")
    print(f"EXP-004: {len(rows)} pasos; snapshots={sorted(snapshots)}")
    print(f"SVG: {output / 'evolution.svg'}")
    print(f"CSV: {output / 'metrics.csv'}")
    print(f"Masa inicial={rows[0]['mass']:.6f}; final={rows[-1]['mass']:.6f}")


if __name__ == "__main__":
    main()
