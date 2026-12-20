# STATUS — Motor HASA v0.1.2 (rama de corrección)

Este registro describe exclusivamente el motor de capa 1. No declara validación
científica, congelación del protocolo ni autorización de experimento confirmatorio.

| Objeto | Estado | Nota |
|---|---|---|
| Núcleo heredado v0.1.1 | `IMPLEMENTED_AND_TESTED` | 50 pruebas locales reportadas históricamente |
| A1 — copia profunda M_entradas | `IMPLEMENTED_TEST_ADDED_CI_PENDING` | regresión para mutación anidada |
| A2 — W/sham pre/post | `IMPLEMENTED_TEST_ADDED_CI_PENDING` | brazos independientes desde copias profundas; regresión mutante |
| A3 — vínculo estructural experiencia/norma | `IMPLEMENTED_TEST_ADDED_CI_PENDING` | consecuencia, acción disponible distinta de la ejecutada y condición/alcance compatibles; no equivale a semántica |
| A4 — orden de M_trayectoria | `IMPLEMENTED_TEST_ADDED_CI_PENDING` | secuencia explícita, duplicados preservados y último registro seleccionado |
| CI externa v0.1.2 | `PENDING_FINAL_RUN` | workflow Python 3.10–3.13; primera corrida push 50586038592: 4/4 SUCCESS; commits posteriores requieren corrida final |
| Auditoría adversarial independiente de v0.1.2 | `PENDING` | PR #52 abierto en borrador |
| Cohorte separada de mecanismo E1 del protocolo v0.5 | `NOT_IMPLEMENTED` | no confundir matriz de observabilidad con cohorte separada |
| Extractor de equivalencia §4.1 | `DESIGNED_ONLY` | no iniciar contrastes de canal sin calibración |
| Márgenes/umbrales/potencia/tamaño muestral §11 | `KNOWN_GAP` | `MARGIN_NOT_PREREGISTERED` |
| Expectativas normativas internas (capa 2) | `KNOWN_GAP` | fuera de capa 1 |
| Experimento confirmatorio | `NOT_EXECUTED_NOT_AUTHORIZED` | no hay resultados científicos |

## Reglas de interpretación

1. `CI PASS != auditoría independiente`.
2. `REPRODUCIBLE != REPLICADO`.
3. Un PASS técnico no acredita verdad, significado ni autorización.
4. `N_ADOPTADA` no se infiere de la sola aceptación estructural; requiere los
   criterios de transferencia y dependencia definidos por el protocolo.
5. La relación A3 es estructural y codificada. No demuestra comprensión
   semántica, experiencia subjetiva ni causalidad psicológica.
6. #47 (protocolo) y #49 (motor) permanecen abiertos hasta revisión y evidencia.
