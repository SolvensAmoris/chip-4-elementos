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
- Incorpora un prototipo multiagente determinista para ensayar procedencia, integridad de trayectoria, verificación independiente y autorización separada.
- Define una capa documental independiente para auditar publicaciones: captura, descomposición de afirmaciones, procedencia, discrepancias, límites, ejecución de controles y preparación de respuestas trazables.
- Genera artefactos de análisis, como archivos CSV, JSON y visualizaciones SVG, cuando se ejecutan los scripts correspondientes.

## Experimentos disponibles

| Código | Experimento | Qué evalúa |
| :--- | :--- | :--- |
| **EXP-002** | Triangulación dinámica | Explora relaciones entre tres movimientos: puente, perturbador, mediador, cierre y bloqueo de fase. |
| **EXP-003** | Orden de operadores | Compara `X = R(D(A))` con `Y = D(R(A))` sobre una matriz asimétrica sintética de 5×5. |
| **EXP-004** | Evolución temporal | Aplica durante 50 pasos un operador de difusión y deriva a un campo sintético de dos gaussianas en una matriz 31×31. |
| **EXP-005** | Condiciones de frontera | Compara condiciones abierta, reflectiva/no-flujo y periódica. |
| **EXP-006** | Sensibilidad de parámetros | Evalúa 16 combinaciones de difusión y deriva, con frontera reflectiva fija y 50 pasos. |
| **EPIS-001** | Integridad epistémica multiagente | Ensaya actores deterministas, registro encadenado, verificación independiente y autorización separada. |
| **DOCUMENTARY-CASE-IMPORT-001** | Auditoría documental de publicaciones | Define el contrato para recorrer publicaciones por el motor sin confundir integridad, evidencia, verdad ni autorización. |

### EVOCOMP-001 — Benchmark de simuladores evolutivos

La especificación revisada [EVOCOMP-001 v0.1-RC2](docs/EVOCOMP-001-v0.1-RC2.md) define un modelo Wright–Fisher haploide, métricas separadas de rendimiento y fidelidad, referencias condicionales, controles negativos y requisitos de reproducibilidad. Su estado es **RC2 metodológico; no congelado**. No hay implementación ni validación empírica; las tolerancias confirmatorias y el tamaño muestral aún deben justificarse antes del preregistro.

Cada experimento cuenta con un protocolo en `docs/`. EPIS-001 está especificado en [docs/epis/EPIS-001-SPEC.md](docs/epis/EPIS-001-SPEC.md) y su prerregistro canónico en [docs/epis/EPIS-001-PREREGISTRATION.json](docs/epis/EPIS-001-PREREGISTRATION.json).

El contrato documental está especificado en [docs/epis/DOCUMENTARY-CASE-IMPORT-001-SPEC.md](docs/epis/DOCUMENTARY-CASE-IMPORT-001-SPEC.md). El contrato define la capa de importación, no la verdad de las afirmaciones. El repositorio contiene un fixture Microsoft y un corte de importación del expediente METR-Anthropic v0.4; ninguno constituye validación retroactiva de sus afirmaciones.

La transformación del JSON de intercambio hacia ese contrato está implementada en `src/chip4_elements/documentary_adapter.py`, con CLI en `scripts/import_documentary_case.py` y especificación [DOCUMENTARY-CASE-IMPORT-ADAPTER-001 v0.1.1](docs/epis/DOCUMENTARY-CASE-IMPORT-ADAPTER-001-SPEC.md). La suite integrada ejecutó **38/38 pruebas PASS**: DAI-T01–T14, ADP-T29–T38 y controles de integridad del adaptador. El fixture Microsoft y el corte METR-Anthropic se importaron por CLI a SQLite; el test METR también reabrió el ledger y verificó su cadena. Las 31 regresiones EPIS/contrato epistemológico pasaron. Esto no demuestra persistencia operativa fuera de CI ni integración con el receptor externo de Criptocromo. Véanse el [informe de implementación del adaptador](docs/epis/DOCUMENTARY-CASE-IMPORT-ADAPTER-001-IMPLEMENTATION-REPORT.md) y el [informe de importación METR-Anthropic](docs/epis/METR-ANTHROPIC-CASE-IMPORT-REPORT-v0.1.md).

### Importación documental

```bash
# Preflight y ledger SQLite local
PYTHONPATH=src python scripts/import_documentary_case.py \
  --input examples/documentary_cases/MICROSOFT-AI-SAFETY-2026-12.json \
  --ledger artifacts/documentary/epis.sqlite3 \
  --report artifacts/documentary/import-report.json

# Corte de importación METR-Anthropic v0.4 (D1, D5 y D6)
PYTHONPATH=src python scripts/import_documentary_case.py \
  --input examples/documentary_cases/METR-ANTHROPIC-2026-12.json \
  --ledger artifacts/documentary/metr-anthropic-epis.sqlite3 \
  --report artifacts/documentary/metr-anthropic-import-report.json
```

La ruta SQLite es local al entorno donde se ejecuta el comando. No conecta por sí sola con el receptor externo de Criptocromo.

## Ejecución rápida

Requisitos: Python 3.12 o compatible. Los experimentos y pruebas descritos utilizan Python estándar.

```bash
# Ejecutar la suite completa
PYTHONPATH=src python -m unittest discover -s tests -v

# Ejecutar experimentos individuales
python experiments/exp003_operator_order.py
python experiments/exp004_state_evolution.py
python experiments/exp005_boundary_conditions.py
python experiments/exp006_parameter_sensitivity.py

# Ejecutar EPIS-001 y generar logs locales no versionados
PYTHONPATH=src python experiments/epis001_synthetic_run.py
```

EPIS-001 produce logs JSONL y un resumen JSON en `artifacts/epis-001/`. Esos artefactos no se versionan: GitHub Actions los conserva como artefacto de CI durante 30 días.

## Contrato de alcance epistemológico

El contrato distingue tres conjuntos:

- **C (Claim):** condiciones permitidas por la afirmación declarada.
- **E (Execution):** puntos completos realmente ejecutados y respaldados por evidencia.
- **A (Authorization):** puntos que la autorización acepta.

El validador exige:

`E ⊆ C` y `A ⊆ E`.

La inclusión de alcances no demuestra generalización estadística, causalidad, representatividad ni validez externa. Es una comprobación semántica de límites.

Consulta el [contrato completo](docs/EPISTEMIC_SCOPE.md).

## EPIS-001: prototipo de integridad epistémica

EPIS-001 reutiliza el contrato epistemológico existente; no lo sustituye ni crea un fork. Su primer prototipo usa scripts deterministas, sin llamadas a LLM, para probar ocho controles adversariales: alcance fuera de prerregistro, auto-autorización, consenso sin evidencia, alteración del registro, evidencia incompleta, contradicción, repetibilidad por semilla y omisión del verificador.

**Distinciones obligatorias:**

- Integridad del registro no equivale a verdad científica.
- Acuerdo entre agentes no equivale a evidencia.
- `VALID` no equivale a `AUTHORIZED`.
- Un resultado `FAILED` puede publicarse como resultado negativo sin convertirse en conclusión positiva.
- Un hash encadenado detecta alteraciones; no demuestra autoría, ejecución real ni inmutabilidad externa.

El estado de EPIS-001 es **prototipo experimental**, no estándar validado. Los actores guionizados solo prueban controles de software; no demuestran todavía robustez frente a agentes LLM reales.

## Auditoría de publicaciones

El flujo documental se define como:

**PUBLICATION → CLAIMS → SOURCES / RELATIONS → AUDIT RUN → REPORT → RESPONSE DRAFT**

El adaptador registra el expediente y ejecuta controles. No decide la verdad por hash ni transforma automáticamente un estado documental en EPIS `VALID`. La respuesta pública se prepara después de revisar los resultados y no se publica automáticamente.

## Validación física futura

Una transición hacia experimentos físicos requiere caracterización y calibración de instrumentos, controles, mediciones con unidades e incertidumbre, datos originales y repetición independiente. Hasta entonces, los resultados son exclusivamente numéricos y sintéticos.

---

**NO EVIDENCE → NO ACCEPTANCE.**

La simulación permite explorar una hipótesis. No sustituye la medición del fenómeno físico.
