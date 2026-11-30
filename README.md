# chip-4-elementos

Investigación exploratoria sobre computación física y soportes materiales de información. El repositorio separa simulaciones numéricas, protocolos experimentales y evidencia física.

## EXP-003 · Orden de operadores
Compara `X = R180(D(A))` con `Y = D(R180(A))`. [Protocolo](docs/EXP-003.md).

## EXP-004 · Evolución temporal
Evoluciona un campo sintético durante 50 pasos y genera SVG y CSV.
```bash
PYTHONPATH=src python -m unittest discover -s tests -v
python experiments/exp004_state_evolution.py
```
Artefactos en `artifacts/exp004/`: snapshots 0, 1, 5, 10, 25, 50 y métricas de masa, pico y centroide. [Protocolo](docs/EXP-004.md).

## EXP-005 · Condiciones de frontera
Compara fronteras abierta, reflectiva/no-flujo y periódica desde el mismo estado inicial. [Protocolo](docs/EXP-005.md).

## EXP-006 · Sensibilidad de parámetros
Barre 16 combinaciones de difusión (`alpha`) y deriva (`drift`) con frontera reflectiva fija. Registra masa, pico y desplazamiento del centroide.
```bash
python experiments/exp006_parameter_sensitivity.py
```
Genera `artifacts/exp006/parameter_sensitivity.csv`. [Protocolo](docs/EXP-006.md).

## Contrato de alcance epistemológico\nCada condición se representa como escalar exacto, rango con límites e inclusividad explícitos o conjunto enumerado. La ejecución debe estar contenida en el claim (E ⊆ C) y la autorización debe estar contenida en la ejecución (A ⊆ E). Las dimensiones deben coincidir; una clave omitida nunca significa “cualquier valor”. Esta inclusión no demuestra generalización estadística a todo el rango. Consulta docs/EPISTEMIC_SCOPE.md.\n\n## Estado epistemológico
Los experimentos son simulaciones matemáticas sintéticas. No equivalen a evidencia de computación acústica ni a resultados físicos sobre grafito, ultrasonido o sinterización. Los experimentos físicos requieren calibración, controles, instrumentación y datos reproducibles.

**NO EVIDENCE → NO ACCEPTANCE.** Cada experimento declara hipótesis, parámetros, métricas, criterios de aceptación y límites de inferencia.
