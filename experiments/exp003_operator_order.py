#!/usr/bin/env python3
"""EXP-003: ¿el orden de los operadores cambia el resultado?"""
from __future__ import annotations

import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))

from chip4_elements.operators import as_grid, exp003  # noqa: E402


def main() -> None:
    # Patrón asimétrico sintético; valores sin unidades físicas.
    initial = as_grid([
        [0, 0, 0, 0, 0],
        [0, 1, 0, 0, 0],
        [0, 0, 2, 0, 0],
        [0, 0, 0, 0.5, 0],
        [0, 0, 0, 0, 0],
    ])
    result = exp003(initial, alpha=0.1, fraction=0.1)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
