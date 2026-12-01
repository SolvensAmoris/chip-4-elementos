# chip-4-elementos

**Investigación exploratoria sobre computación física y soportes materiales de información.**

Este repositorio desarrolla modelos numéricos reproducibles y contratos formales para delimitar qué se declara, qué se ejecuta y qué puede autorizarse. Mantiene separadas las simulaciones matemáticas, los protocolos experimentales y la evidencia obtenida de un sistema físico.

> **Principio rector: NO EVIDENCE → NO ACCEPTANCE.**
>
> Los experimentos incluidos actualmente son simulaciones matemáticas sintéticas. No constituyen evidencia de computación acústica ni resultados físicos sobre grafito, ultrasonido, cristales o sinterización.

## Qué hace este repositorio

- Organiza experimentos numéricos reproducibles con parámetros, métricas y protocolos explícitos.
- Compara operadores discretos, evolución temporal, condiciones de frontera y sensibilidad de parámetros.
- Aplica un contrato de alcance epistemológico para impedir que una autorización exceda las condiciones realmente ejecutadas.
- Genera artefactos de análisis, como archivos CSV y visualizaciones SVG, cuando se ejecutan los scripts correspondientes.

## Experimentos disponibles

| Código | Experimento | Qué evalúa |
| :--- | :--- | :--- |
| **EXP-002** | Triangulación dinámica | Explora relaciones entre tres movimientos: puente, perturbador, mediador, cierre y bloqueo de fase. |
| **EXP-003** | Orden de operadores | Compara `X = R(D(A))` con `Y = D(R(A))` sobre una matriz asimétrica sintética de 5×5. Evalúa si el orden de rotación, difusión y deriva cambia el resultado. |
| **EXP-004** | Evolución temporal | Aplica durante 50 pasos un operador de difusión y deriva a un campo sintético de dos gaussianas en una matriz 31×31. Registra masa, valor máximo y centroide. |
| **EXP-005** | Condiciones de frontera | Compara condiciones abierta, reflectiva/no-flujo y periódica, manteniendo el mismo estado inicial y el mismo operador. |
| **EXP-006** | Sensibilidad de parámetros | Evalúa 16 combinaciones de difusión (`alpha`) y deriva (`drift`), con frontera reflectiva fija y 50 pasos. |

Cada experimento cuenta con un protocolo en `docs/`:

- [EXP-002 · Triangulación dinámica](docs/EXP-002.md) · [Dashboard HTML](docs/EXP-002-dashboard.html) · [Contrato CHIP](docs/EXP-002-contract.json)\n- [EXP-003 · Orden de operadores](docs/EXP-003.md)
- [EXP-004 · Evolución temporal](docs/EXP-004.md)
- [EXP-005 · Condiciones de frontera](docs/EXP-005.md)
- [EXP-006 · Sensibilidad de parámetros](docs/EXP-006.md)

## Ejecución rápida

Requisitos: Python 3.12 o compatible. Los experimentos y pruebas descritos utilizan Python estándar.

Desde la raíz del repositorio:

```bash
# Ejecutar la suite completa
PYTHONPATH=src python -m unittest discover -s tests -v

# Ejecutar experimentos individuales
python experiments/exp002_triad.py\npython experiments/exp003_operator_order.py
python experiments/exp004_state_evolution.py
python experiments/exp005_boundary_conditions.py
python experiments/exp006_parameter_sensitivity.py
```

Los scripts generan sus salidas en `artifacts/`. Por ejemplo:

- EXP-004: `artifacts/exp004/evolution.svg` y `artifacts/exp004/metrics.csv`.
- EXP-005: `artifacts/exp005/boundary_metrics.csv`.
- EXP-006: `artifacts/exp006/parameter_sensitivity.csv`.

Los artefactos se generan localmente y no se versionan automáticamente. EXP-002 genera `artifacts/exp002/results.json`, `metrics.csv` e `index.html`; su workflow conserva esos resultados como artefacto de CI. Consulta cada protocolo para conocer sus métricas, criterios y límites.

## Contrato de alcance epistemológico

El contrato distingue tres conjuntos:

- **C (Claim):** condiciones permitidas por la afirmación declarada.
- **E (Execution):** puntos completos realmente ejecutados y respaldados por evidencia.
- **A (Authorization):** puntos que la autorización acepta.

El validador exige:

`E ⊆ C` y `A ⊆ E`.

El claim puede declarar dominios mediante valores exactos, rangos o conjuntos. En cambio, la ejecución y la autorización enumeran puntos completos efectivamente observados. No se infieren intervalos ni combinaciones que no fueron ejecutadas.

Las dimensiones deben coincidir. Una dimensión ausente o una colección vacía no significa “cualquier valor”. Tampoco se interpreta una lista de ensayos como un producto cartesiano de todas sus condiciones.

**La inclusión de alcances no demuestra generalización estadística, causalidad, representatividad ni validez externa.** Es una comprobación semántica de límites. Para sostener inferencias más amplias se necesita un diseño experimental y un análisis adecuados.

Consulta el [contrato completo](docs/EPISTEMIC_SCOPE.md).

## Estructura del repositorio

```text
chip-4-elementos/
├── docs/                  # Protocolos y contrato epistemológico
├── experiments/           # Scripts EXP-003 a EXP-006
├── src/chip4_elements/    # Código fuente
├── tests/                 # Pruebas unitarias y regresiones
└── index.html              # Presentación web del proyecto
```

## Validación física futura

Una transición hacia experimentos físicos (por ejemplo, acústica, ultrasonido, grafito o sinterización) requiere, como mínimo:

- caracterización y calibración de los instrumentos y del montaje;
- controles experimentales y variables documentadas;
- mediciones instrumentales con unidades, incertidumbre y trazabilidad;
- datos originales y procedimientos reproducibles;
- repetición independiente antes de sostener conclusiones generales.

Hasta que exista esa evidencia, los resultados de este repositorio deben interpretarse exclusivamente dentro de los modelos numéricos y condiciones documentadas.

---

**NO EVIDENCE → NO ACCEPTANCE.**

La simulación permite explorar una hipótesis. No sustituye la medición del fenómeno físico.
