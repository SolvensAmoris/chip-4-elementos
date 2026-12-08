# DOCUMENTARY-CASE-IMPORT-ADAPTER-001 — Informe de implementación inicial

**Versión del adaptador:** 0.1.0  
**Contrato:** DOCUMENTARY-CASE-IMPORT-001 v0.1.1  
**Fecha de ejecución:** 2026-12-08  
**Estado:** IMPLEMENTACIÓN INICIAL / SUITE INTEGRADA PASS / COBERTURA DAI PARCIAL  
**Autor:** Luis Alberto Burciaga Miker

## 1. Resultado ejecutivo

La implementación inicial del adaptador se incorporó al repositorio y se ejecutó en GitHub Actions.

| Control | Resultado |
|---|---:|
| Suite adversarial integrada | **20/20 PASS** |
| Regresión EPIS-001 | PASS |
| Regresión epistemic contract | PASS |
| Total de pruebas de regresión existentes ejecutadas | **31/31 PASS** |
| Fixture Microsoft por CLI | **PASS** |
| Evento de importación en EventLedger en memoria | 1 |
| Eventos CLAIM_VALIDATED | 0 |
| Eventos AUTHORIZATION_GRANTED | 0 |

**Run reproducible:** https://github.com/SolvensAmoris/chip-4-elementos/actions/runs/48140250360  
**Commit probado:** `2cc22659e2f245d53747699e4de667c7e90b0162`

La ejecución de CI reportó el estado del preflight como `VALID` para el paquete Microsoft. Este estado significa únicamente que el paquete pasó los controles estructurales implementados.

## 2. Artefactos implementados

- `src/chip4_elements/documentary_adapter.py`: parser JSON estricto, serialización canónica, validación de objetos y referencias, checks por fuente, aplicación de techos documentales, hash y emisión del evento de importación.
- `scripts/import_documentary_case.py`: interfaz CLI para ejecutar el preflight y generar un reporte JSON.
- `tests/test_documentary_adapter.py`: veinte pruebas integradas.
- `examples/documentary_cases/MICROSOFT-AI-SAFETY-2026-12.json`: fixture documental con tres fuentes independientes, cuatro claims y checks específicos por fuente.
- `.github/workflows/documentary-adapter.yml`: ejecución automática de suite, fixture y regresiones.

El adaptador utiliza la clase real `EventLedger` de `starkcore_epis.ledger`. La prueba/CLI construye un ledger en memoria. No escribe en un ledger persistente ni activa el receptor externo de Criptocromo.

## 3. Matriz de cobertura de veinte pruebas

| Prueba integrada | Cobertura principal |
|---|---|
| 01 | ADP-T01: el payload no decide el evento |
| 02 | ADP-T02: FOUND en blog no se copia al PDF |
| 03 | ADP-T03: NOT_FOUND no se convierte en contradicción |
| 04 | ADP-T04 y DAI-T14: captura parcial no puede marcarse completa |
| 05 | ADP-T05: insignia visual no autentica identidad |
| 06 | ADP-T06: permalink pendiente no se reemplaza por URL inventada |
| 07 | ADP-T07: quinto punto obstruido conserva captura PARTIAL |
| 08 | ADP-T08: relación resumen no sustentada se rechaza |
| 09 | ADP-T09 y DAI-T04: dos URLs del mismo emisor no son corroboración independiente |
| 10 | ADP-T10: estado por fuente no es enum documental global |
| 11 | ADP-T11 y DAI-T01: referencias a fuentes inexistentes bloquean |
| 12 | ADP-T12 y DAI-T02: fuente inaccesible no sostiene CORROBORADO |
| 13 | ADP-T13: campo superior desconocido se rechaza |
| 14 | ADP-T14 y DAI-T08/09: hash sensible al contenido y serialización determinista |
| 15 | ADP-T15 y DAI-T10: eventos de validación/autorización prohibidos |
| 16 | ADP-T16: convergencia conceptual no implica respaldo institucional |
| 17 | DAI-T05: CORREGIDA exige historia y DocChange |
| 18 | DAI-T07: techo de limitación impide promoción |
| 19 | DAI-T11: preflight incompleto no escribe evento |
| 20 | Fixture Microsoft: importación única y sin eventos de validación/autorización |

Los controles DAI cubiertos son T01, T02, T04, T05, T07, T08, T09, T10, T11 y T14. Esta matriz no declara ejecutada la suite completa DAI-T01–T14.

## 4. Fixture Microsoft: resultado observado

El paquete contiene:
- 3 fuentes: PDF institucional, artículo web oficial y captura parcial de X.
- 1 publicación: captura atribuida visualmente a `@satyanadella`, sin permalink.
- 4 afirmaciones: A1, A2, A2b y A3.
- Checks source-scoped para cada cotejo disponible.

La matriz conserva:
- A2: `FOUND` en F-BLOG-01.
- A2: `NOT_FOUND` en F-PDF-01.
- A2b: `FOUND` en F-BLOG-01.
- A2b: `NOT_FOUND` en F-PDF-01.
- A3: `FOUND` como texto visible de la captura parcial F-X-01.

Hash canónico del paquete: `3c8854480705212f27089c8fdb0d4e47d7aee4d0be31917a547aec5708cf2a2d`.

La importación emitió un único `DOCUMENTARY_CASE_IMPORTED`. No se emitieron `CLAIM_VALIDATED` ni `AUTHORIZATION_GRANTED`. A3 permanece `INSCRITO); la captura sigue PARTIAL y la identidad/permalink no se elevan.

## 5. Cobertura pendiente

No se han ejecutado como casos separados:
- DAI-T03: afirmación de parte interesada tratada como corroboración independiente de su propio hecho.
- DAI-T06: cambio de estado sin historial append-only.
- DAI-T12: interpretación indebida de AuditRun VALID como verdad de claims.
- DAI-T13: respuesta pública con claim_refs insuficientes.

Además, el paquete de intercambio actual se limita a los objetos y campos definidos por la especificación del adaptador; no implementa todavía un flujo de publicación de ResponseDraft ni un AuditRun documental completo.

Por tanto, **20/20 PASS no equivale a 30/30 pruebas contractuales**. La suite DAI completa y los casos restantes requieren una fase adicional.

## 6. Límites de la evidencia de ejecución

- GitHub Actions demuestra que el código del commit probado ejecutó los comandos indicados en el runner de CI.
- El resultado no autentica las fuentes externas ni demuestra la verdad material de las afirmaciones.
- El EventLedger fue usado en memoria; no se persistió un evento en el ledger operativo de EPIS.
- No se ejecutó Criptocromo ni su receptor externo.
- No se realizó una auditoría independiente de seguridad del código.

## 7. Dictamen

**Implementación inicial: DEMOSTRADA EN CI.**  
**Suite integrada de veinte casos: PASS.**  
**Regresiones EPIS/epistemic contract: PASS.**  
**Importación documental del fixture Microsoft: PASS en ledger en memoria.**  
**Contrato DAI completo: PARCIALMENTE CUBIERTO.**  
**Integración persistente con EPIS/Criptocromo: NO DEMOSTRADA.**

Regla preservada:

`DOCUMENTARY_CASE_IMPORTED ≠ CLAIM_VALIDATED ≠ AUTHORIZATION_GRANTED`

La prueba acredita que el adaptador pudo inscribir el paquete estructuralmente y conservar resultados por fuente. No acredita que Microsoft tenga razón, que el post de X esté autenticado ni que StarkCore haya sido adoptado o validado.
