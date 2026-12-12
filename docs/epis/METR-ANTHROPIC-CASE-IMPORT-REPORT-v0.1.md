# SIEA-001 — Informe de importación del expediente METR-Anthropic

**Versión:** 0.1  
**Fecha:** 12 de diciembre de 2026  
**Expediente de origen:** `SolvensAmoris/error-mathematics/CASE_STUDY_METR_ANTHROPIC.md`, v0.4  
**Paquete:** `examples/documentary_cases/METR-ANTHROPIC-2026-12.json`  
**Estado:** IMPORTACIÓN ESTRUCTURAL ACEPTADA EN CI / ALCANCE PARCIAL DEL EXPEDIENTE

## 1. Resultado

El paquete superó el preflight del adaptador DOCUMENTARY-CASE-IMPORT-ADAPTER-001 v0.1.1 contra el contrato DOCUMENTARY-CASE-IMPORT-001 v0.1.2.

| Objeto | Importado |
|---|---:|
| DocCase | 1 |
| DocSource | 3 |
| DocClaim | 8 |
| DocRelation | 8 |
| DocDiscrepancy | 3 |
| DocChange | 1 |
| Publication | 0 |
| DocLimitation | 0 |
| source_claim_checks | 0 |

El paquete es un **corte de importación acotado**, no la importación integral de las 41 afirmaciones ni de las 11 fuentes del expediente v0.4.

## 2. Fuentes y afirmaciones

Se preservaron como objetos distintos:

- **F1:** Anthropic, anuncio del programa de evaluadores independientes, 15-oct-2026.
- **F2:** METR, evaluación de aceleración de I+D, 5-nov-2026.
- **F6:** Dario Amodei, *We Must Pace the Frontier*, sep-2026.

Se importaron las afirmaciones A3, A5, A7, A9, A10, A16, A30 y A41, conservando sus identificadores, atribuciones y estados documentales. A41 permanece CORREGIDA y su formulación anterior se conserva mediante CH-A41.

## 3. Discrepancias importadas

| ID | Tipo | Estado | Tratamiento |
|---|---|---|---|
| D1 | SCOPE_MISMATCH | PRESERVED_TENSION | Compromiso público F6 y marcos de publicación F1/F2 se conservan como tensión de alcance; no se infiere incumplimiento. |
| D5 | SCOPE_MISMATCH | RESOLVED | «Alto acceso» de F2 no equivale a «acceso de nivel empleado» de F1. |
| D6 | SCOPE_MISMATCH | RESOLVED | Los derechos de publicación de F1 no se trasladan a F2, que declara términos propios. |

Los campos `resolved_at` se conservan con precisión de día (`2026-12-07`), correspondiente a la fecha de corte de la versión v0.4. La hora exacta de las decisiones no está documentada y no se inventa.

## 4. Pruebas

Workflow CI: [run 42](https://github.com/SolvensAmoris/chip-4-elementos/actions/runs/49013012878)

- ADP-T01–T38: **38/38 PASS**.
- ADP-T37: importa el paquete real, comprueba los conteos, reabre SQLite y verifica la cadena.
- ADP-T38: altera el ámbito de D5; el preflight rechaza la relación fuera de ámbito y no emite evento.
- Importación CLI del paquete METR-Anthropic con SQLite: **PASS**.
- Regresiones EPIS-001 y contrato epistemológico: **31/31 PASS**.

El evento registrado es únicamente `DOCUMENTARY_CASE_IMPORTED`. No se emitieron `CLAIM_VALIDATED` ni `AUTHORIZATION_GRANTED`.

**Payload hash:** `8ff915ba87c3c3d4320687bf82f26f9214610825a58f31acf6827e456578bfc6`  
**Event hash:** `4deac3ba57fe86fae745ded866483589fb2e36f98e765f4bc249ba6392787e5d`

## 5. Límites

- Esta ejecución demuestra aceptación estructural del corte importado, no verdad material de las afirmaciones.
- No se importó aún la matriz completa de cotejos claim-fuente (`source_claim_checks`).
- No se incorporaron F3, F4, F5, F7–F11, ni las afirmaciones restantes.
- No se importaron D2, D3, D4 y D7 en esta pasada.
- No se verificaron independientemente los contratos internos ni la evidencia redactada.
- SQLite se verificó dentro del runner CI; esto no demuestra despliegue remoto, backups, replicación o control de acceso multiusuario.
- No se generó todavía un informe automático Markdown/PDF desde un paquete canónico completo.

## 6. Dictamen

**VERIFICADO:** el corte METR-Anthropic v0.4 representado por el paquete JSON pasa el preflight, conserva tres discrepancias estructuradas, la corrección A41 y sus relaciones; su evento SQLite sobrevive a reapertura y verificación de cadena.

**PARCIAL:** la importación del expediente METR-Anthropic como conjunto completo.

**NO DEMOSTRADO:** evaluación automatizada de la verdad de las afirmaciones, reproducción de evidencia no pública, generación integral del informe y persistencia operativa fuera del runner.

`DOCUMENTARY_CASE_IMPORTED ≠ CLAIM_VALIDATED ≠ AUTHORIZATION_GRANTED`
