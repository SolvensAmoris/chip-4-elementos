# STATUS — Motor HASA v0.1

Vocabulario controlado. Este archivo es el registro de estado del motor;
no del protocolo (que vive en el repo `chip-4-elementos`) ni de ningún
expediente confirmatorio.

| Objeto | Estado | Nota |
|---|---|---|
| Núcleo (CRN, ledger, memoria, canales, agente, ablación, transferencia) | `IMPLEMENTED_AND_TESTED` | 44 pruebas locales, todas en verde |
| Medición de retención | `IMPLEMENTED_UNVERIFIED` | requiere corpus de calibración |
| Extractor de equivalencia §4.1 | `DESIGNED_ONLY` | no iniciar contrastes de canal sin él |
| Márgenes/umbrales/potencia §11 | `KNOWN_GAP` | `MARGIN_NOT_PREREGISTERED` en toda clasificación |
| Expectativas normativas (capa 2) | `KNOWN_GAP` | fuera de capa 1 por diseño |
| Publicación en GitHub | `NO_AUTORIZADA` | pendiente decisión del dueño |
| Experimentos confirmatorios | `NO_AUTORIZADOS` | el orden de §11 de v0.4 NO está cerrado |

Reglas de este registro:

1. `REPRODUCIBLE != REPLICADO`: reproducir el demo localmente no replica nada.
2. Un `PASS` del motor es una verificación TÉCNICA de plomería, no evidencia
   científica ni autorización confirmatoria.
3. `UNKNOWN != PASS`: `SCOPE_NOT_COVERED` y `MARGIN_NOT_PREREGISTERED` son
   respuestas válidas y finales del motor, no errores a tapar.
4. Congelar el preregistro (§11) es prerrequisito para CUALQUIER ejecución
   con ambición confirmatoria. No congelar aquí.