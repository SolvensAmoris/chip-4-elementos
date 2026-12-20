# Motor HASA — `hasa_motor` v0.1.1

Implementación de referencia del **esqueleto técnico** del motor de simulación
para **NEURÍA · HASA-001** (protocolo `PROTOCOL-v0.4-DRAFT.md`, repo
`SolvensAmoris/chip-4-elementos`). Capa 1: agentes computacionales explícitos,
deterministas, de tiempo discreto.

## Historial de versiones

| Versión | Estado |
|---|---|
| v0.1 | Versión auditada original (ZIP `hasa-001-motor-audit-v0.1.zip`, SHA-256 `052654f5...315f`). 44 pruebas. |
| v0.1.1 | Corrige los dos hallazgos de auditoría externa: **H1** (mutabilidad del ledger por referencia) y **H2** (comando de ejecución del demo no reproducible desde el repo). 50 pruebas. Sin cambios en los demás módulos ni en el contenido hasheado de la cadena (`run_hash` idéntico a v0.1). |

**Ninguna de las dos versiones está auditada adversarialmente de punta a punta:
la revisión externa de v0.1 solo cubrió el artefacto empaquetado, y v0.1.1
queda pendiente de revisión adversarial.**

## Estado

`ESQUELETO_TÉCNICO` — `IMPLEMENTED_AND_TESTED` (plomería) ·
**NO es un experimento confirmatorio.** No hay márgenes, umbrales, calibración
ni tamaño muestral congelados: todo PENDIENTE por el orden de §11 de v0.4.
Ejecutar el demo produce registros de trazabilidad, no datos científicos.

## Componentes (clasificación IS)

| Componente | Implementación | Pruebas | Clasificación |
|---|---|---|---|
| CRN indexado por evento (`rng.py`) | sí | `test_componentes.TestCRN` | `IMPLEMENTED_AND_TESTED` |
| Ledger append-only SHA-256 (`ledger.py`) | sí | `TestLedger` (adversarial de tamper) + `TestLedgerInmutabilidadH1` (v0.1.1) | `IMPLEMENTED_AND_TESTED` |
| Partición M = M_entradas ⊕ M_trayectoria (`memory.py`, **resuelve E2**) | sí | `TestMemoriaE2` | `IMPLEMENTED_AND_TESTED` |
| Canales tipados L^pkg / L^beh (`channels.py`, **M1**) | sí | `TestCanalesM1D3` | `IMPLEMENTED_AND_TESTED` |
| Matriz de observabilidad por brazo (`observability.py`, **resuelve E1**) | sí | `TestObservabilidadE1` | `IMPLEMENTED_AND_TESTED` |
| Agente + O_sym/O_beh (`agent.py`, **M2/M3/D4**) | sí | `TestAgente` | `IMPLEMENTED_AND_TESTED` |
| Retirada pareada W/sham + prueba de dependencia (`ablation.py`) | sí | `TestAblacion`, `TestEngine` | `IMPLEMENTED_AND_TESTED` |
| Transferencia C=0, Q plano (`transfer.py`, **D2**) | sí | `TestTransferenciaD2` | `IMPLEMENTED_AND_TESTED` |
| Medición externa de retención (`measurement.py`) | parcial | indirecta | `IMPLEMENTED_UNVERIFIED` — sin corpus de calibración |
| Extractor de calibración de equivalencia (§4.1 de v0.4) | **no** | — | `DESIGNED_ONLY` |
| Estadística confirmatoria, márgenes, potencia (§11) | **no** | — | `KNOWN_GAP` — `MARGIN_NOT_PREREGISTERED` |
| Expectativas normativas internas (capa 2, LLM) | **no** | — | `KNOWN_GAP` — fuera de capa 1 por diseño |

## Resolución de hallazgos implementada

- **E1** → matriz de observabilidad: brazos simbólicos enmascarados; el
  contraste de ablación H2 en T1/T2 devuelve `UNKNOWN/SCOPE_NOT_COVERED`,
  jamás PASS ni FAIL por cero estructural.
- **E2** → `Memory.substitute_trayectoria`: la intervención contrafactual
  sustituye SOLO trayectoria; las entradas quedan intactas por contrato.
- **E3** → alcance declarado: `M2` fija `C→A` exclusivo y las observaciones de
  O_beh se congelan preC; la conformidad social sostiene normas preadquiridas,
  no alimenta adquisición (limitación declarada, no corregible con controles).
- **D1** → etiquetas `N_IMPUESTA`/`N_DESPLEGADA`/`N_ADOPTADA-CONDUCTUAL`;
  "emergencia normativa" no es un claim disponible en capa 1.
- **D2** → `run_transfer` es el único criterio de adopción; sin umbral
  preregistrado devuelve `UNKNOWN/MARGIN_NOT_PREREGISTERED`.
- **D3** → `measurement.py` (medición) y `agent.py` (O_beh) son componentes
  separados sin importación cruzada; el extractor de calibración sigue
  `DESIGNED_ONLY` y se mantiene FUERA del runtime de agentes.
- **D4** → `elaborate()` produce R_elab exclusivamente desde la vista de
  trayectoria; el payload literal es inaccesible en producción.

## Correcciones de auditoría (v0.1.1)

Hallazgos de la revisión externa del artefacto v0.1 y su corrección:

- **H1 — Mutabilidad del ledger por referencia**: la interfaz pública
  (`entries`, `append`) devolvía referencias directas a estructuras internas;
  un llamador podía alterar el registro sin romper la cadena. Corregido con
  copias defensivas profundas (`copy.deepcopy`) en la vista `entries`, en el
  valor devuelto por `append` y en el payload a la ingesta. `tamper()`
  conserva su función adversarial exclusivamente para pruebas. Pruebas:
  `TestLedgerInmutabilidadH1` (6). El contenido hasheado no cambia:
  `run_hash` de v0.1.1 es idéntico al de v0.1.
- **H2 — Comando de validación no reproducible**: `COMANDOS.md` de v0.1
  documentaba el demo con una ruta externa al repositorio. Corregido a
  `PYTHONPATH=. python3 VALIDACION/demo_resumen.py` desde la raíz del
  proyecto; ejecutado realmente, salida en `VALIDACION/demo-run.txt`.

## Invariantes (IS)

`REP != STATE` · `UNKNOWN != PASS` · `NO_SELF_AUTHORIZATION` ·
`NO_SILENT_POLICY_MUTATION` · integridad criptográfica ≠ verdad.
El ledger no autoriza nada: solo acredita correspondencia con contenido
hasheado.

## Ejecución

Desde la raíz del proyecto (`research/NEURIA/HASA-001/motor/`):

```
cd research/NEURIA/HASA-001/motor
PYTHONPATH=. python3 -m unittest discover -s tests    # 50 pruebas
PYTHONPATH=. python3 VALIDACION/demo_resumen.py       # demo (corregido, H2)
```

Comandos completos, entorno y resultados reales: `VALIDACION/COMANDOS.md`.
Salidas íntegras: `VALIDACION/run-validation.txt` y `VALIDACION/demo-run.txt`.

Dependencias: stdlib únicamente (Python ≥ 3.10). Sin red, sin reloj, sin
aleatoriedad no sembrada: la misma semilla produce el mismo `run_hash`.

## Límites epistemológicos de capa 1

La convergencia conductual NO distingue norma de imitación (§7 de v0.4;
Muralidharan et al., arXiv:2609.26481). El vocabulario deóntico
{EXPECTED, PERMITTED, PROHIBITED} es diseñado y cerrado: ninguna salida de
este motor puede producir una categoría normativa fuera de ese espacio, y esa
imposibilidad es una LIMITACIÓN DECLARADA, no un defecto. Ver `STATUS.md`.