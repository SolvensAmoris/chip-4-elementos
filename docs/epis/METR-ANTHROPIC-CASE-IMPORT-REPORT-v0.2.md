# SIEA-001 — Informe de importación METR-Anthropic

**Versión:** 0.2  
**Fecha de formalización de esta importación:** 12 de diciembre de 2026  
**Expediente de origen:** `SolvensAmoris/error-mathematics/CASE_STUDY_METR_ANTHROPIC.md`, v0.4  
**Paquete:** `examples/documentary_cases/METR-ANTHROPIC-2026-12.json`  
**Estado:** D1–D7 IMPORTADAS / VALIDACIÓN ESTRUCTURAL EN CI

## 1. Resultado

El paquete `v0.4-import.2` superó el preflight del adaptador DOCUMENTARY-CASE-IMPORT-ADAPTER-001 v0.1.1 contra el contrato DOCUMENTARY-CASE-IMPORT-001 v0.1.2.

| Objeto | Importado |
|---|---:|
| DocCase | 1 |
| DocSource | 8 |
| DocClaim | 17 |
| DocRelation | 21 |
| DocDiscrepancy | 7 |
| DocChange | 1 |
| Publication | 0 |
| DocLimitation | 0 |
| source_claim_checks | 0 |

El corte contiene las ocho afirmaciones importadas originalmente (A3, A5, A7, A9, A10, A16, A30, A41), cuatro afirmaciones originales adicionales (A2, A14, A28, A37) y cinco claims suplementarios vinculados a D2–D4. Estos últimos usan IDs `D2-C1`, `D2-C2`, `D3-C1`, `D4-C1` y `D4-C2`; no se presentan como IDs de la matriz histórica A1–A41.

## 2. Discrepancias

| ID | Tipo | Estado | Tratamiento |
|---|---|---|---|
| D1 | SCOPE_MISMATCH | PRESERVED_TENSION | Se conserva la tensión entre compromiso público F6 y los distintos marcos de publicación F1/F2; no se infiere incumplimiento. |
| D2 | SCOPE_MISMATCH | RESOLVED | La estimación global subjetiva de alrededor de 2× no es el mismo estimando que la tendencia AECI de 1.9× (IC 95% 1.5–2.8×). |
| D3 | TEMPORAL_MISMATCH | RESOLVED | Se separan fecha del evento (domingo por la noche en California) y fechas editoriales 6/7 dic. No se atribuye zona horaria a una marca que no la muestra. |
| D4 | TEMPORAL_MISMATCH | RESOLVED | CSA describe el estado actual al 17 oct; Anthropic expresa una aspiración futura de incorporar varios evaluadores al nivel 3. |
| D5 | SCOPE_MISMATCH | RESOLVED | «Alto acceso» de F2 no equivale a acceso de nivel empleado en F1. |
| D6 | SCOPE_MISMATCH | RESOLVED | Los términos de publicación de F1 no se trasladan a F2. |
| D7 | SCOPE_MISMATCH | RESOLVED | Se distingue ausencia de honorarios en F2, tokens/acceso gratuitos y política general F4; no se afirma ausencia de toda relación económica. |

Los cuatro tratamientos formalizados en esta ampliación usan `resolved_at=2026-12-12`, fecha de formalización de la resolución en el esquema v0.1.2. El expediente v0.4 no individualiza la fecha histórica de tratamiento; no se atribuye retroactivamente esa fecha al análisis original.

## 3. Fuentes añadidas

- **F4:** política pública de METR sobre independencia financiera, acceso, transparencia y restricciones contractuales.
- **F5:** nota de Cloud Security Alliance, fuente secundaria que describe a METR como único participante actual del nivel 3 el 17-oct-2026 y reconoce que se basa en F1.
- **F9-REUTERS:** artículo republicado por Investing.com, con copyright Reuters; fecha visible 6-dic 23:10 y actualización 7-dic 04:10, sin zona horaria mostrada.
- **F9-AA:** Anadolu Agency, 7-dic; indica que la declaración fue hecha tarde el domingo.
- **F9-EDGE:** The Edge Malaysia, 7-dic; especifica que el post fue escrito el domingo por la noche en California. Su origen editorial independiente no queda completamente establecido.

No se incorporó AFP/Yahoo en esta pasada porque no era necesario para resolver D3 y no se recuperó directamente durante esta revisión. Tampoco se cuenta cada URL como corroboración independiente automática.

## 4. Pruebas

Workflow de importación documental: [run 52](https://github.com/SolvensAmoris/chip-4-elementos/actions/runs/49014750577)

- ADP-T01–T40: **40/40 PASS**.
- ADP-T37: importa el paquete METR, reabre SQLite y verifica la cadena.
- ADP-T38: rechaza relación fuera de ámbito en D5.
- ADP-T39: verifica D1–D7, estados y claims suplementarios.
- ADP-T40: rechaza relación fuera de ámbito en D3 sin emitir evento.
- CLI Microsoft + SQLite: **PASS**.
- CLI METR-Anthropic + SQLite: **PASS**.
- Regresiones EPIS/contrato epistemológico: **31/31 PASS**.

El evento de importación es únicamente `DOCUMENTARY_CASE_IMPORTED`. No se emiten `CLAIM_VALIDATED` ni `AUTHORIZATION_GRANTED`.

## 5. Límites

- El paquete no importa las 11 fuentes ni todos los 41 claims del expediente v0.4.
- No incluye F3, F7–F8, F10–F11, ni el anexo A completo.
- `source_claim_checks` sigue vacío; la matriz de cotejo claim-fuente no está completa.
- El post original de X para D3 no fue recuperado.
- F5 es una fuente secundaria dependiente de F1; no es corroboración independiente de los términos de Anthropic.
- La importación no valida la verdad material de los claims ni la seguridad de los modelos.
- SQLite fue probado dentro del runner CI; no demuestra servicio remoto, backup, replicación o control de acceso multiusuario.
- No se genera aún un informe Markdown/PDF automáticamente desde el paquete canónico.

## 6. Dictamen

**VERIFICADO:** el corte importado contiene D1–D7 con referencias resolubles; el adaptador acepta el paquete, rechaza los controles negativos de ámbito, importa a SQLite y verifica la cadena tras reapertura.

**PARCIAL:** cobertura del expediente METR-Anthropic v0.4; siguen faltando fuentes, afirmaciones y la matriz completa de cotejos.

**NO DEMOSTRADO:** verdad material automatizada, reproducibilidad de evidencia no pública, desempeño posterior del programa F1 y persistencia operativa fuera de CI.

`DOCUMENTARY_CASE_IMPORTED ≠ CLAIM_VALIDATED ≠ AUTHORIZATION_GRANTED`

## Historial

- **v0.1:** corte inicial D1, D5 y D6; 3 fuentes, 8 claims, 8 relaciones, 3 discrepancias.
- **v0.2:** incorpora D2, D3, D4 y D7; individualiza fuentes secundarias de D3 y añade claims suplementarios explícitos; 8 fuentes, 17 claims, 21 relaciones, 7 discrepancias.
