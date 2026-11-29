# chip-4-elementos

Investigación exploratoria sobre computación física y soportes materiales de información. El repositorio separa simulaciones numéricas, protocolos experimentales y evidencia física.

## Primer avance: EXP-003

Estudia si el orden de dos operadores discretos cambia el resultado:

`X = R180(D(A))` frente a `Y = D(R180(A))`, donde `D` aplica difusión y después deriva a la derecha.

### Ejecutar

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
python experiments/exp003_operator_order.py
```

No requiere dependencias externas. Python 3.10+.

## Estado epistemológico

EXP-003 es una simulación matemática sintética. No equivale a una demostración de computación acústica ni a evidencia sobre grafito, ultrasonido o sinterización. Los resultados físicos deberán registrarse por separado con instrumentos, calibración, controles y datos reproducibles.

## Principio de trabajo

**NO EVIDENCE → NO ACCEPTANCE.** Cada experimento debe declarar hipótesis, parámetros, métricas, criterios de aceptación y límites de inferencia.
