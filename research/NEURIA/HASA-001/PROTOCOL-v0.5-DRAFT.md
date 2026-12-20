# NEURÍA · HASA-001 — Enmienda v0.5 (DRAFT)

**Identificador:** NEURIA-HASA-001  
**Estado:** `DRAFT_NOT_FROZEN_NOT_IMPLEMENTED_NOT_EXECUTED`  
**Rama:** `research/neuria-hasa-001-protocol-v0.5`  
**Base normativa:** `PROTOCOL-v0.4-DRAFT.md`, blob SHA-1 `f46af2168231e9f2bd3d76ffe9150dc249ecaf1a`, incorporado a `main` mediante PR #46.  
**Revisión respondida:** cuarta revisión adversarial, issue [#47](https://github.com/SolvensAmoris/chip-4-elementos/issues/47).  
**Antecedentes:** issue #44; PR #45 (v0.3) y PR #46 (v0.4).

## 0. Naturaleza de esta enmienda

Este documento es una enmienda normativa delta sobre v0.4. No reemplaza ni modifica el archivo histórico v0.4. Para cualquier lectura consolidada, se aplica v0.4 más las cláusulas de esta enmienda. Las disposiciones D1–D4 y M1–M3 de v0.4 permanecen vigentes salvo modificación expresa aquí.

La enmienda no implementa el motor, no ejecuta pruebas ni experimentos, no valida empíricamente los mecanismos y no congela el preregistro.

## 1. E1 — Observabilidad y ablación H2

### 1.1 Separación de cohortes

La ablación de operadores H2 se ejecutará en una **cohorte de mecanismo separada** de la cohorte primaria de transmisión T1/T2/T3. Los resultados de la cohorte de mecanismo no se interpretarán como efectos del canal de transmisión.

En la cohorte de mecanismo, todos los brazos emparejados reciben la misma demostración conductual paterna estandarizada, congelada antes de asignar el estado de los operadores. Por tanto, (A_{observada,padre}) está disponible para (O_{beh}) tanto cuando (O_{sym}) está activo como cuando está deshabilitado. Contenido, momento y disponibilidad son idénticos entre brazos y no dependen de C.

### 1.2 Estimandos marginales

- Ablación de (O_{sym}): estima su contribución marginal a la generación de candidatas en presencia de la ruta inferencial (O_{beh}).
- Ablación de (O_{beh}): estima su contribución marginal en presencia de la ruta simbólica (O_{sym}).

El control conserva idénticas entradas, estado inicial, escenarios, opciones, presupuesto y streams aleatorios; solo se deshabilita el operador bajo prueba. No se sustituye por un clasificador alternativo.

En la cohorte primaria de transmisión, las acciones paternas solo son observables cuando el canal T3 las incluye como (L^{beh}). Esas observaciones no alimentan la ablación H2. Así se evita tanto una ruta inferencial vacía por construcción como la contaminación del estimando de canal.

La ablación prueba necesidad marginal del operador en esta arquitectura y cohorte; no demuestra emergencia, novedad normativa ni necesidad universal.

## 2. E2 — Partición de M y contrafactual

Se sustituye la descripción ambigua de (M) por la siguiente partición obligatoria:

[
M_t = M^{entradas}_t \oplus M^{trayectoria}_t
]

- **(M^{entradas}_t):** artefactos y datos entregados en el episodio actual: (R_{rec,t}), escenario, opciones y demás entradas exógenas fijadas por el diseño.
- **(M^{trayectoria}_t):** estado derivado de la historia del agente: memoria acumulada, registros endógenos y transformaciones persistentes producidas por episodios anteriores.

La prueba contrafactual de §6.3 de v0.4 conservará byte a byte idéntico (M^{entradas}), incluidos (R_{rec}), escenario y opciones. La única intervención autorizada será sustituir (M^{trayectoria}) por un estado basal/ablacionado definido antes del piloto.

(R_{rec}) no se elimina, altera ni se arrastra junto con la ablación. Si el motor no puede intervenir únicamente (M^{trayectoria}) preservando (M^{entradas}), el resultado no podrá etiquetarse (N_{ADOPTADA}); quedará como (N_{DESPLEGADA}) o aceptación registrada. Si la decisión no cambia bajo la intervención aislada, no se acredita dependencia causal de (M^{trayectoria}).

## 3. E3 — Alcance de HASA-001c

Se mantiene íntegra la restricción M2 de v0.4: (C\rightarrow A) exclusivamente, sin ruta directa o indirecta (C\rightarrow N); (O_{beh}) solo procesa demostraciones congeladas pre-C. No se relaja esta restricción.

Su consecuencia debe declararse expresamente en §§1, 8 y 15 de v0.4:

> En comunidades C=1, (O_{beh}) no adquiere candidatas desde conductas producidas bajo la señal social. Como la prueba de Transferencia se realiza en C=0, el componente social de HASA-001c mide mantenimiento/persistencia de normas preadquiridas bajo refuerzo social, no adquisición normativa nueva ni institucionalización primaria.

En consecuencia, se sustituirá el uso de “institucionalización” como resultado medido por “mantenimiento normativo bajo conformidad/refuerzo social” o “persistencia de normas preadquiridas bajo C=1”. La adquisición conductual se evalúa separadamente bajo las condiciones C=0 y Transferencia ya establecidas. No se amplía el claim más allá de lo identificable.

## 4. E4 — Correcciones editoriales obligatorias

Aplicar sobre la copia de trabajo consolidada de v0.4:

1. En §12, ordenar los controles como 15, 16, 17: selección de padres antes de copia trivial en elaboración.
2. En §9, renumerar las subsecciones heredadas como §§9.1–9.4, no 8.1–8.4.
3. Retirar el pie “NEURÍA · HASA-001 · v0.4 DRAFT” de su posición intermedia y colocarlo al final real del documento. En una consolidación v0.5, el pie debe decir “NEURÍA · HASA-001 · v0.5 DRAFT”.

## 5. Matriz de trazabilidad

| Hallazgo | Cláusula de respuesta | Estado documental |
|---|---|---|
| E1 | §1.1–1.2 | ESPECIFICADO; requiere revisión de satisfacibilidad |
| E2 | §2 | ESPECIFICADO; requiere verificación de aislamiento en implementación futura |
| E3 | §3 | ALCANCE DELIMITADO; M2 preservada |
| E4 | §4 | CORRECCIONES DEFINIDAS; aplicar en consolidación editorial |

## 6. Estado y prohibiciones

- v0.4 histórica: preservada; blob base sin modificar.
- Esta enmienda: DRAFT; no congelada.
- EPIS-001: no modificado.
- Motor HASA: NO IMPLEMENTADO.
- Pruebas y experimentos: NO EJECUTADOS.
- Validación empírica: NO DEMOSTRADA.
- Preregistro confirmatorio: NO CONGELADO.
- PR/merge de v0.5: NO AUTORIZADO por esta enmienda.

**Siguiente hito:** revisión adversarial de E1 y E2, verificando que el contraste H2 tenga entradas disponibles y que la intervención contrafactual preserve realmente (M^{entradas}). La enmienda documental no basta para declarar resueltos esos riesgos.

---

NEURÍA · HASA-001 · v0.5 DRAFT
