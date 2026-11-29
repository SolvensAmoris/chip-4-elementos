# chip-4-elementos

Investigación exploratoria sobre computación física y soportes materiales de información. El repositorio separa simulaciones numéricas, protocolos experimentales y evidencia física.

## EXP-003 · Orden de operadores

Compara `X = R180(D(A))` con `Y = D(R180(A))`. Véase [docs/EXP-003.md](docs/EXP-003.md).

## EXP-004 · Evolución temporal

Evoluciona un campo sintético durante 50 pasos y genera una hoja de calor SVG y un CSV con métricas por paso.

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
python experiments/exp004_state_evolution.py
```

Artefactos generados en `artifacts/exp004/`:
- `evolution.svg`: snapshots 0, 1, 5, 10, 25 y 50.
- `metrics.csv`: masa, pico y centroide en cada paso.

Detalles: [docs/EXP-004.md](docs/EXP-004.md).

## Estado epistemológico

Los experimentos actuales son simulaciones matemáticas sintéticas. No equivalen a evidencia de computación acústica ni a resultados físicos sobre grafito, ultrasonido o sinterización. Los experimentos físicos requieren calibración, controles, instrumentación y datos reproducibles.

**NO EVIDENCE → NO ACCEPTANCE.** Cada experimento debe declarar hipótesis, parámetros, métricas, criterios de aceptación y límites de inferencia.
