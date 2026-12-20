# Motor HASA — `hasa_motor` v0.1

Implementación de referencia del **esqueleto técnico** del motor de simulación
para **NEURÍA · HASA-001** (protocolo `PROTOCOL-v0.4-DRAFT.md`, repo
`SolvensAmoris/chip-4-elementos`). Capa 1: agentes computacionales explícitos,
deterministas, de tiempo discreto.

## Estado

`ESQUELETO_TÉCNICO` — `IMPLEMENTED_AND_TESTED` (plomería) ·
**NO es un experimento confirmatorio.** No hay márgenes, umbrales, calibración
ni tamaño muestral congelados: todo PENDIENTE por el orden de §11 de v0.4.
Ejecutar el demo produce registros de trazabilidad, no datos científicos.

## Componentes (clasificación IS)

| Componente | Implementación | Pruebas | Clasificación |
|---|---|---|---|
| CRN indexado por evento (`rng.py`) | sí | `test_componentes.TestCRN` | `IMPLEMENTED_AND_TESTED` |
| Ledger append-only SHA-256 (`ledger.py`) | sí | `TestLedger` (incluye adversarial de tamper) | `IMPLEMENTED_AND_TESTED` |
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

## Invariantes (IS)

`REP != STATE` · `UNKNOWN != PASS` · `NO_SELF_AUTHORIZATION` ·
`NO_SILENT_POLICY_MUTATION` · integridad criptográfica ≠ verdad.
El ledger no autoriza nada: solo acredita correspondencia con contenido
hasheado.

## Ejecución

```
cd /opt/data/investigaciones/hasa-001-motor
python3 -m unittest discover -s tests        # 44 pruebas
python3 -c "from hasa_motor.engine import run; import json; \
    print(json.dumps(run(), indent=1)[:2000])"
```

Dependencias: stdlib únicamente (Python ≥ 3.10). Sin red, sin reloj, sin
aleatoriedad no sembrada: la misma semilla produce el mismo `run_hash`.

## Límites epistemológicos de capa 1

La convergencia conductual NO distingue norma de imitación (§7 de v0.4;
Muralidharan et al., arXiv:2609.26481). El vocabulario deóntico
{EXPECTED, PERMITTED, PROHIBITED} es diseñado y cerrado: ninguna salida de
este motor puede producir una categoría normativa fuera de ese espacio, y esa
imposibilidad es una LIMITACIÓN DECLARADA, no un defecto. Ver `STATUS.md`.