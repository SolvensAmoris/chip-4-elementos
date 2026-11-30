#!/usr/bin/env python3
"""EXP-006: barrido de sensibilidad de difusión y deriva."""
from __future__ import annotations

import csv
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))

from experiments.exp004_state_evolution import initial_field  # noqa: E402
from experiments.exp005_boundary_conditions import step, total_mass  # noqa: E402

ALPHAS = (0.05, 0.10, 0.15, 0.20)
DRIFTS = (0.00, 0.05, 0.10, 0.20)
BOUNDARY = "reflect"
DEFAULT_STEPS = 50


def centroid(grid):
    mass = total_mass(grid)
    if mass <= 0:
        return 0.0, 0.0
    cy = sum(y * value for y, row in enumerate(grid)
             for value in row) / mass
    cx = sum(x * value for row in grid
             for x, value in enumerate(row)) / mass
    return cx, cy


def _materialize_parameter_values(values, name):
    """Materialize one-shot iterables and validate their numeric contents."""
    try:
        values = tuple(values)
    except TypeError as exc:
        raise ValueError(f"{name} debe ser un iterable de números") from exc

    if not values:
        raise ValueError(f"{name} no puede estar vacío")
    for value in values:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError(f"cada valor de {name} debe ser numérico")
        if not math.isfinite(value):
            raise ValueError(f"cada valor de {name} debe ser finito")
    return values


def run(alphas=ALPHAS, drifts=DRIFTS, steps=DEFAULT_STEPS, size=31):
    # Materialize before validation: generators are one-shot iterables.
    alphas = _materialize_parameter_values(alphas, "alphas")
    drifts = _materialize_parameter_values(drifts, "drifts")

    if isinstance(steps, bool) or not isinstance(steps, int):
        raise ValueError("steps debe ser un entero")
    if steps < 0:
        raise ValueError("steps debe ser >= 0")
    if isinstance(size, bool) or not isinstance(size, int):
        raise ValueError("size debe ser un entero")
    if size < 5:
        raise ValueError("size debe ser >= 5")
    if any(not 0 <= a <= 0.25 for a in alphas):
        raise ValueError("alpha debe estar en [0, 0.25]")
    if any(not 0 <= d <= 1 for d in drifts):
        raise ValueError("drift debe estar en [0, 1]")

    initial = initial_field(size)
    initial_mass = total_mass(initial)
    initial_peak = max(max(row) for row in initial)
    initial_cx, initial_cy = centroid(initial)
    records = []
    for alpha in alphas:
        for drift in drifts:
            state = initial
            for _ in range(steps):
                state = step(state, alpha=alpha, drift=drift,
                             boundary=BOUNDARY)
            mass = total_mass(state)
            peak = max(max(row) for row in state)
            cx, cy = centroid(state)
            records.append({
                "boundary": BOUNDARY, "alpha": alpha, "drift": drift,
                "steps": steps, "mass": mass,
                "mass_fraction": mass / initial_mass if initial_mass else 0.0,
                "peak": peak, "peak_fraction": peak / initial_peak if initial_peak else 0.0,
                "centroid_x": cx, "centroid_y": cy,
                "centroid_dx": cx - initial_cx, "centroid_dy": cy - initial_cy,
            })
    return records


def main():
    output = ROOT / "artifacts" / "exp006" / "parameter_sensitivity.csv"
    output.parent.mkdir(parents=True, exist_ok=True)
    records = run()
    with output.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(records[0]))
        writer.writeheader()
        writer.writerows(records)
    print(f"EXP-006: {len(records)} combinaciones; frontera={BOUNDARY}; pasos={DEFAULT_STEPS}")
    print(f"CSV: {output}")


if __name__ == "__main__":
    main()
