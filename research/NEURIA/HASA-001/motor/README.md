# Motor HASA — `hasa_motor` v0.1.2

Implementación de referencia del **esqueleto técnico** del motor de simulación
para **NEURÍA · HASA-001** (protocolo `PROTOCOL-v0.5-DRAFT.md`, repo
`SolvensAmoris/chip-4-elementos`). Capa 1: agentes computacionales explícitos,
deterministas, de tiempo discreto.

## Historial de versiones

| Versión | Estado |
|---|---|
| v0.1 | Versión auditada original (ZIP `hasa-001-motor-audit-v0.1.zip`, SHA-256 `052654f5...315f`). 44 pruebas. |
| v0.1.1 | Corrige H1/H2 del artefacto v0.1. 50 pruebas locales reportadas. |
| v0.1.2 | Rama de resolución A1–A4: copia profunda de entradas; snapshots pre/post W/sham; vínculo estructural experiencia-norma; rasgos de trayectoria ordenados; regresiones adversariales y CI externa añadidas. **Pendiente de ejecución CI y auditoría**. |

**v0.1.2 aún no está verificada.** La rama incorpora correcciones y pruebas, pero hasta que GitHub Actions ejecute la matriz y un tercero revise el código y resultados, el estado es `IMPLEMENTED_UNVERIFIED`. No afirmar cierre de A1–A4 antes de CI verde y revisión.

## Estado

`ESQUELETO_TÉCNICO` — `IMPLEMENTED_UNVERIFIED` (rama v0.1.2; CI pendiente) ·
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
| Matriz de observabilidad por brazo (`observability.py`) | sí | `TestObservabilidadE1` | `IMPLEMENTED_AND_TESTED` para clasificación de observabilidad; **no implementa la cohorte de mecanismo separada exigida por v0.5 §1** |
| Agente + O_sym/O_beh (`agent.py`, **M2/M3/D4**) | sí | `TestAgente` | `IMPLEMENTED_AND_TESTED` |
| Retirada pareada W/sham + prueba de dependencia (`ablation.py`) | sí | `TestAblacion`, `TestEngine` | `IMPLEMENTED_AND_TESTED` |
| Transferencia C=0, Q plano (`transfer.py`, **D2**) | sí | `TestTransferenciaD2` | `IMPLEMENTED_AND_TESTED` |
| Medición externa de retención (`measurement.py`) | parcial | indirecta | `IMPLEMENTED_UNVERIFIED` — sin corpus de calibración |
| Extractor de calibración de equivalencia (§4.1 de v0.4) | **no** | — | `DESIGNED_ONLY` |
| Estadística confirmatoria, márgenes, potencia (§11) | **no** | — | `KNOWN_GAP` — `MARGIN_NOT_PREREGISTERED` |
| Expectativas normativas internas (capa 2, LLM) | **no** | — | `KNOWN_GAP` — fuera de capa 1 por diseño |

## Resolución de hallazgos implementada

- **Observabilidad por canal** → matriz de clasificación: brazos simbólicos
  enmascarados; el contraste H2 en T1/T2 devuelve `UNKNOWN/SCOPE_NOT_COVERED`.
  Esto NO implementa la cohorte de mecanismo separada exigida por v0.5 §1;
  ese requisito sigue pendiente en el motor.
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

## Resolución A1–A4 (v0.1.2, pendiente de verificación)

- **A1:** `MEntradas.receive()` aplica `copy.deepcopy` al payload para impedir
  que mutaciones posteriores de estructuras anidadas alteren el estado recibido.
- **A2:** W y sham parten de copias profundas independientes del mismo snapshot basal;
  se registran snapshots pre/post. La prueba adversarial usa un agente que muta estado al decidir; debe producir
  `FAIL/INVARIANCE_VIOLATED`.
- **A3:** `N_ADOPTADA` no se emite automáticamente. `_accept_rule` exige un
  registro de experiencia con consecuencia observada que respalde la acción: una acción candidata distinta
  de la ejecutada tras `data_loss`, o la misma acción ejecutada tras
  `cache_preserved`; además, condición/alcance compatibles. Esto es una relación estructural
  codificada, NO comprensión semántica ni prueba causal del significado.
- **A4:** los rasgos de `M_trayectoria` conservan secuencia y duplicados.
  `O_sym` y `R_elab` resuelven cada campo usando el registro de mayor secuencia.
  No se usa orden lexicográfico como sustituto del tiempo.

La suite nueva contiene regresiones para A1–A4. La ejecución externa se define
en `.github/workflows/hasa-motor-v012.yml` (Python 3.10–3.13). El resultado
de CI todavía debe observarse antes de declarar resueltos los hallazgos.
