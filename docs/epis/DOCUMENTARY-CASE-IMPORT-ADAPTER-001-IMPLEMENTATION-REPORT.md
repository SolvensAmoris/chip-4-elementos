# DOCUMENTARY-CASE-IMPORT-ADAPTER-001 — Informe de implementación y segunda ejecución

**Versión del adaptador:** 0.1.0  
**Contrato:** DOCUMENTARY-CASE-IMPORT-001 v0.1.1  
**Fecha de ejecución:** 2026-12-08  
**Estado:** 28/28 INTEGRADAS PASS / SQLITE LOCAL PROBADO / LÍMITES DE INTEGRACIÓN ABIERTOS  
**Autor:** Luis Alberto Burciaga Miker

## 1. Resultado ejecutivo

La segunda fase cerró las cuatro brechas de prueba identificadas en el informe inicial, añadió persistencia transaccional local y restringió los ledgers documentales al único tipo de evento permitido.

| Control | Resultado |
|---|---:|
| Suite adversarial integrada | **28/28 PASS** |
| Controles DAI-T01–T14 | **14/14 cubiertos** en nivel de control/prueba indicado abajo |
| Regresión EPIS-001 + epistemic contract | **31/31 PASS** |
| Fixture Microsoft por CLI | **PASS** |
| Almacenamiento SQLite | **PASS** |
| Reapertura y verificación de cadena | **PASS** |
| Detección de alteración persistida | **PASS** |
| Rechazo de eventos distintos a DOCUMENTARY_CASE_IMPORTED | **PASS** |
| Eventos CLAIM_VALIDATED / AUTHORIZATION_GRANTED | **0 / 0** |

**Run reproducible:** https://github.com/SolvensAmoris/chip-4-elementos/actions/runs/48142686007  
**Commit probado:** `0ea91d172a5c9194524a8a656ec4b5f6235f469f`

El runner de GitHub Actions reportó `VALID` para el preflight del fixture Microsoft y `SQLITE_DURABLE` para el modo de almacenamiento seleccionado. VALID significa que los controles estructurales implementados pasaron; no significa que las afirmaciones sean verdaderas.

## 2. Cambios implementados

- `src/chip4_elements/documentary_adapter.py`: una fuente interesada no puede usar una relación `SUPPORTS` para corroborar el hecho material que ella misma declara. Se conserva la distinción entre acreditar una declaración y probar el hecho declarado. Las correcciones requieren `previous_text` y un `DocChange` cuyos valores anterior/nuevo coincidan exactamente. El ledger en memoria rechaza cualquier evento distinto de `DOCUMENTARY_CASE_IMPORTED`.
- `src/chip4_elements/documentary_outputs.py`: validadores de frontera para historial append-only, interpretación de AuditRun y referencias de afirmaciones en borradores de respuesta.
- `src/chip4_elements/persistent_ledger.py`: ledger SQLite transaccional. Cada escritura obtiene bloqueo de escritura, verifica la cadena existente y agrega el siguiente evento encadenado. Solo admite `DOCUMENTARY_CASE_IMPORTED`.
- `scripts/import_documentary_case.py`: opción `--ledger <ruta.sqlite3>` para almacenamiento durable local; sin ella sigue usando memoria.
- `tests/test_documentary_adapter.py`: 28 pruebas integradas.
- `.github/workflows/documentary-adapter.yml`: ejecuta suite, fixture en SQLite y regresiones.

## 3. Matriz de cobertura

| Prueba | Control |
|---|---|
| 01–20 | Conservan los dieciséis controles ADP y pruebas previas DAI/fixture Microsoft |
| 21 | DAI-T03: fuente interesada no corrobora el hecho material que ella misma atribuye |
| 22 | DAI-T06: el historial de cambios propuesto debe preservar literalmente el prefijo previo |
| 23 | DAI-T12: AuditRun VALID devuelve claims_truth=NOT_ASSESSED y authorization=NOT_GRANTED |
| 24 | DAI-T13: cada afirmación estructurada del ResponseDraft debe referir claims existentes |
| 25 | Persistencia SQLite: importación, cierre/reapertura y verificación de la misma cadena/hash |
| 26 | Integridad SQLite: modificación de un evento almacenado detectada al reabrir |
| 27 | Allowlist: los ledgers en memoria y SQLite rechazan CLAIM_VALIDATED y otros tipos no documentales |
| 28 | Corrección válida: DocChange coincide exactamente con previous_text y el texto nuevo |

Cobertura DAI-T01–T14:
- T01: referencia inexistente, prueba 11.
- T02: fuente inaccesible como único apoyo, prueba 12.
- T03: emisor interesado, prueba 21.
- T04: URLs del mismo emisor, prueba 09.
- T05: CORREGIDA sin historial, prueba 17.
- T06: historial append-only, prueba 22.
- T07: techo de limitación, prueba 18.
- T08: hash alterado, prueba 14.
- T09: serialización determinista, prueba 14.
- T10: eventos prohibidos, prueba 15.
- T11: preflight incompleto sin evento, prueba 19.
- T12: VALID no equivale a verdad, prueba 23.
- T13: claim_refs por afirmación, prueba 24.
- T14: captura parcial no se presenta como íntegra, prueba 04.

**Calificación de cobertura:** T01–T11 y T14 se ejercitan en el adaptador de importación; T06, T12 y T13 se ejercitan mediante validadores de frontera independientes. Esto no equivale a disponer de un flujo completo de AuditRun/ResponseDraft dentro del sobre de importación.

## 4. Resultado del fixture Microsoft

El fixture conserva tres fuentes distintas: PDF institucional, artículo web oficial y captura parcial de X. Mantiene cuatro afirmaciones y cotejos source-scoped:

- A2: `FOUND` en F-BLOG-01 y `NOT_FOUND` en F-PDF-01.
- A2b: `FOUND` en F-BLOG-01 y `NOT_FOUND` en F-PDF-01.
- A3: `FOUND` como texto visible en F-X-01, sin autenticar identidad ni permalink.

El preflight emitió un único `DOCUMENTARY_CASE_IMPORTED`. No emitió `CLAIM_VALIDATED` ni `AUTHORIZATION_GRANTED`.

Hash canónico del paquete: `3c8854480705212f27089c8fdb0d4e47d7aee4d0be31917a547aec5708cf2a2d`.

## 5. Persistencia: qué se probó y qué no

El ledger SQLite:
1. crea una tabla de eventos con secuencia única;
2. ejecuta cada append dentro de una transacción `BEGIN IMMEDIATE`;
3. verifica toda la cadena previa antes de agregar;
4. calcula el hash del evento y conserva el enlace con el anterior;
5. detecta JSON almacenado alterado o cadena inválida al reabrir;
6. rechaza tipos de evento distintos de `DOCUMENTARY_CASE_IMPORTED`.

Las pruebas 25–27 verifican persistencia entre instancias, integridad y allowlist de eventos.

El workflow guardó el archivo SQLite bajo `/tmp` del runner. Por tanto, la prueba demuestra persistencia local transaccional y reapertura durante la prueba, **no persistencia operativa fuera del runner**, backup, replicación, control de acceso multiusuario ni resistencia a un administrador con acceso directo a la base de datos.

## 6. Límites que permanecen

- No se ejecutó el receptor externo de Criptocromo.
- No se integró todavía un flujo completo de AuditRun y ResponseDraft en el sobre documental; los validadores de salida son funciones independientes.
- No se ha auditado seguridad del archivo SQLite, gestión de claves, permisos del sistema operativo ni concurrencia distribuida.
- La cadena hash detecta modificaciones respecto de la secuencia conservada; no es firma digital, sello de tiempo confiable ni prueba de autoría.
- La ejecución no autentica fuentes externas ni demuestra la verdad material de los claims.

## 7. Dictamen

**Adaptador de importación: IMPLEMENTADO Y EJECUTADO EN CI.**  
**Suite integrada: 28/28 PASS.**  
**Controles DAI T01–T14: cubiertos, con T06/T12/T13 en validadores de frontera independientes.**  
**Regresiones EPIS/epistemic contract: 31/31 PASS.**  
**Ledger SQLite local: persistencia, reapertura y detección de alteración demostradas.**  
**Allowlist de eventos en ledger documental: probada.**  
**Integración operativa persistente con Criptocromo: NO DEMOSTRADA.**

`DOCUMENTARY_CASE_IMPORTED ≠ CLAIM_VALIDATED ≠ AUTHORIZATION_GRANTED`

`AUDIT_RUN VALID ≠ CLAIMS TRUE ≠ RESPONSE AUTHORIZED`

La segunda ejecución demuestra que el adaptador puede importar el fixture Microsoft y conservar un evento en almacenamiento SQLite verificable bajo las condiciones probadas. No demuestra que Microsoft tenga razón, que el post de X esté autenticado ni que StarkCore haya sido adoptado o validado.
