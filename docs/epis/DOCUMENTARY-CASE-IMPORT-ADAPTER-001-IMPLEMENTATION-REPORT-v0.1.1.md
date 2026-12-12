# DOCUMENTARY-CASE-IMPORT-ADAPTER-001 — Informe de implementación v0.1.1

**Contrato destino:** DOCUMENTARY-CASE-IMPORT-001 v0.1.2  
**Fecha:** 2026-12-12  
**Estado:** 36/36 pruebas integradas PASS; 31/31 regresiones PASS  
**Commit:** `1ce0de8d2ebfd2d290f3593fe61241873effaf2a`  
**Workflow:** https://github.com/SolvensAmoris/chip-4-elementos/actions/runs/49011507943

## 1. Cambio

Se formalizó DocDiscrepancy como objeto estructurado y se endureció el preflight del adaptador.

Campos obligatorios:
- `discrepancy_id`, `discrepancy_type`, `description`;
- `claim_ids`, `source_ids`, `relation_ids`;
- `status`.

Estados admitidos: `OPEN`, `RESOLVED`, `PRESERVED_TENSION`.

RESOLVED y PRESERVED_TENSION exigen `resolution_note` y `resolved_at` en formato ISO-8601. OPEN rechaza esos metadatos. Las relaciones deben resolver a claims y fuentes existentes, y cada relación debe pertenecer al ámbito declarado por la discrepancia.

Se añadió además consistencia bidireccional: el `relation_ids` de cada DocClaim debe enumerar exactamente las relaciones que apuntan a ese claim. La discrepancia no altera automáticamente el estado documental de ninguna afirmación.

## 2. Cobertura nueva

| Prueba | Control |
|---|---|
| ADP-T29 | Acepta una discrepancia estructurada y completamente referenciada. |
| ADP-T30 | Rechaza relaciones inexistentes. |
| ADP-T31 | Rechaza relaciones fuera del ámbito declarado. |
| ADP-T32 | RESOLVED exige nota y fecha. |
| ADP-T33 | PRESERVED_TENSION exige justificación y fecha válida. |
| ADP-T34 | OPEN no admite metadatos de resolución. |
| ADP-T35 | El índice de relaciones del claim debe coincidir con los objetos DocRelation. |
| ADP-T36 | Rechaza estados de discrepancia fuera del enum. |

## 3. Ejecución CI

- Suite del adaptador: **36/36 PASS**.
- Regresiones EPIS-001 y contrato epistemológico: **31/31 PASS**.
- Importación del fixture Microsoft mediante CLI: **PASS**.
- Ledger SQLite local, reapertura y verificación: **PASS**.
- Eventos `CLAIM_VALIDATED` o `AUTHORIZATION_GRANTED`: **0 emitidos**.

El fixture Microsoft conserva `doc_discrepancies: []`. No se inventó una discrepancia para demostrar el mecanismo; la prueba positiva usa un fixture sintético aislado.

## 4. Límites

- No se importó todavía el expediente METR-Anthropic real.
- El sobre de intercambio sigue siendo distinto del paquete raíz normalizado propuesto. La integración de `audit_runs` y `response_drafts` permanece pendiente.
- No existe todavía un generador de informes Markdown/PDF desde un JSON canónico completo.
- SQLite se probó en el runner; no demuestra persistencia operativa remota, backup, replicación ni control de acceso multiusuario.

**Dictamen:** la entidad DocDiscrepancy y su validación estructural están implementadas y probadas en CI. La producción sistemática de discrepancias a partir de expedientes reales todavía no está demostrada.

`DISCREPANCY_RECORDED ≠ CLAIM_FALSE ≠ AUDIT_AUTHORIZED`
