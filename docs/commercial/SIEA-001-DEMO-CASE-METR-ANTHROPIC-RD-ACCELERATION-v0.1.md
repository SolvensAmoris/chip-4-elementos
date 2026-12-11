# SIEA-001 — Caso demostrativo público
## Evaluación documental del informe de METR sobre aceleración de I+D en Anthropic (octubre de 2026)

**ID:** SIEA-DEMO-2026-METR-RD-01  
**Versión:** 0.1  
**Fecha de corte:** 11 de diciembre de 2026  
**Estado:** ANÁLISIS DOCUMENTAL PRELIMINAR; NO ES PERITAJE NI CERTIFICACIÓN  
**Objeto:** examinar qué puede sostenerse públicamente sobre el alcance, acceso, límites de publicación, metodología y estimaciones cuantitativas del informe de METR publicado el 5 de noviembre de 2026.

> **Separación de expedientes:** este documento no sustituye ni modifica SIEA-DEMO-2026-ANTHROPIC-METR-01, que trata la revisión de METR del 20 de octubre de 2026 sobre el Risk Report de Anthropic de agosto. El presente caso trata el encargo distinto de evaluación de aceleración de I+D realizado entre el 12 de agosto y el 29 de octubre de 2026.

## 1. Pregunta de auditoría

¿Qué límites y condiciones deben acompañar la lectura pública de los hallazgos de METR sobre aceleración de I+D en Anthropic, y qué tan robusta es la cifra titular de 1.9x frente a decisiones metodológicas documentadas por el propio METR?

No se intenta determinar la tasa real de progreso de Anthropic ni validar de forma independiente sus datos internos. Se examina la trazabilidad pública entre afirmaciones, fuentes, alcance y límites.

## 2. Fuentes primarias

**S1. METR, Independent Assessment of AI R&D Acceleration at Anthropic in October 2026**, publicado el 5-nov-2026. PDF público de 51 páginas.  
https://metr.org/anthropic-ai-rd-acceleration-assessment-oct-2026.pdf

**S2. Versión web del mismo informe**, METR, 5-nov-2026. Se usa para contrastar el contenido web y las actualizaciones visibles.  
https://metr.org/blog/2026-11-05-anthropic-ai-rd-acceleration-assessment/

S1 y S2 son dos representaciones del mismo informe, no dos corroboraciones independientes. Para las afirmaciones sobre el análisis de METR, el propio informe es la fuente primaria.

## 3. Matriz de afirmaciones

| ID | Afirmación examinada | Referencia verificable | Clasificación |
|---|---|---|---|
| C01 | METR realizó una evaluación de alto acceso entre el 12 de agosto y el 29 de octubre de 2026, con el propósito de evaluar la aceleración de I+D en Anthropic. | S1, pp. 2, 10–11; S2, “Executive summary” y “Process details”. | INSCRITO |
| C02 | Esta evaluación fue distinta del programa de evaluadores independientes anunciado por Anthropic el 15 de octubre; no implicó acceso “employee-like” no mediado ni acceso de consulta a modelos no públicos. | S1, p. 11; AEF-1, ítems 1.1 y 1.1.1, p. 45. METR dice: “In particular, this project is not the one described in Anthropic's October 15 update on independent evaluators.” | INSCRITO |
| C03 | El alcance contratado originalmente incluía verificar la asignación de cómputo, especialmente entre capacidades y seguridad; Anthropic canceló ese componente antes de que METR alcanzara conclusiones sustantivas sobre el uso de cómputo. | S1, p. 15; S2, “Anthropic canceled a compute allocation component of this assessment”. | LIMITADO |
| C04 | Anthropic tuvo derechos unilaterales de redacción de información no pública. METR pudo divulgar la existencia y términos generales del proceso, si hubo redacciones y si sus conclusiones dependían de información redactada. | S1, pp. 1, 11–13 y 43; S2, “Redaction summary” y “Process details”. | INSCRITO |
| C05 | El checklist AEF-1v1 marcó No en 4.1 (detalle metodológico suficiente para revisión independiente) y 4.6 (el proveedor no tenía autoridad para redactar resultados preocupantes); marcó Yes en 3.4 (control editorial de METR sobre la presentación final) y 4.7 (divulgación clara de la autoridad de redacción). | S1, pp. 48–49. | INSCRITO |
| C06 | El informe identifica como debilidad de robustez adversarial que Claude participó profundamente en la recolección, análisis y redacción; METR dice que Claude intervino en la mayoría de la recolección/análisis recibidos, una parte significativa de documentos y la mayoría de su propio análisis. | S1, p. 40; S2, “Adversarial robustness”. | INSCRITO |
| C07 | METR utilizó Claude para clasificar las notas de entrevistas respecto de si respaldaban una aceleración mayor a 2x atribuible a IA; reportó 2 Yes, 3 Leans yes, 4 Borderline/unclear, 0 Leans no y 2 No. | S1, pp. 36–39; S2, “Interviews broadly support AI doubling the rate of growth”. | INSCRITO |
| C08 | La estimación central de aceleración AECI fue 1.9x [IC 95%: 1.5–2.8x], pero variar la función de enlace produjo estimaciones entre 1.1x y 2.9x con ajustes fuera de muestra cercanos. | S1, pp. 21–24; tabla de funciones de enlace en p. 24. Complementary log-log: 1.1x, R² 87.1%; log-log: 2.9x, R² 86.9%. | LIMITADO |
| C09 | La cifra cambia también al variar qué modelos se incluyen y qué fechas se usan: la matriz reporta 1.39x al combinar modelos Anthropic y otros modelos públicos con fechas internas y públicas; 1.09x al usar todos los modelos públicos y fechas públicas. | S1, pp. 28–30, especialmente matriz de p. 30. | LIMITADO |
| C10 | El PDF consultado registra una actualización del 6 de noviembre que corrigió AEF-1, ítem 1.1, de Yes a No. No se localizó en el PDF una entrada del 25 de noviembre; esa fecha no debe atribuirse a esta versión sin identificar otra versión verificable. | S1, p. 50; contraste con S2, versión web consultada el 11-dic-2026. | NO_ESTABLECIDO respecto del 25-nov |

## 4. Hallazgos

### H1. Dos evaluaciones distintas; el acceso debe atribuirse por encargo

La evaluación de aceleración de I+D comenzó el 12 de agosto y terminó el 29 de octubre. METR declara que no pretendía tener acceso “employee-like” y que no recibió acceso de consulta a modelos no públicos. El propio texto excluye expresamente que este proyecto sea el anunciado por Anthropic el 15 de octubre.

**Resultado:** no se debe fusionar este encargo con el programa posterior ni describirlo como acceso no mediado. “Alto acceso” y “employee-like access” no son equivalentes.

### H2. La verificación de cómputo quedó fuera antes de una conclusión sustantiva

El contrato inicial incluía verificar la asignación de cómputo entre capacidades y seguridad. El componente fue cancelado a mitad del proyecto antes de que METR llegara a conclusiones sustantivas sobre el uso de cómputo.

**Resultado:** el estado correcto es LIMITADO / NO_ESTABLECIDO. La cancelación no demuestra una asignación incorrecta, ni permite concluir que existió una mala distribución. NOT_FOUND ≠ FALSE.

### H3. La transparencia sobre redacciones no elimina la restricción de reproducibilidad pública

El checklist registra simultáneamente autonomía editorial de METR sobre la presentación (3.4 = Yes), ausencia de detalle metodológico suficiente para revisión independiente (4.1 = No), autoridad unilateral de Anthropic para redactar resultados preocupantes (4.6 = No) y divulgación de esa autoridad (4.7 = Yes).

**Resultado:** no es correcto concluir simplemente que METR “no era independiente”. Tampoco es correcto equiparar control editorial con acceso irrestricto a publicar evidencia no pública. La transparencia del límite permite evaluar el alcance del reporte, pero no restituye al público la evidencia redactada.

### H4. Claude formó parte del proceso epistémico que el informe describe

METR identifica expresamente como “Adversarial robustness weakness 2” la dependencia de Claude en varias etapas. Además, Claude clasificó las notas de entrevistas. METR afirma que no detectó discrepancias significativas compatibles con sesgo sistemático al contrastar con entrevistas humanas y que sospecha que el riesgo no fue significativo.

**Resultado:** debe registrarse la dependencia del instrumento y la evaluación que METR hizo de ella. No se puede convertir esa limitación en prueba de sesgo, manipulación o invalidez de todo el informe.

### H5. El 1.9x no es una constante independiente del modelo estadístico

La función logística estándar produjo 1.9x. Otras funciones de enlace dieron 1.1x y 2.9x, aunque los R² fuera de muestra fueron 87.1% y 86.9%, respectivamente. METR indica que la calidad de ajuste es similar y que no tiene razones a priori fuertes para preferir varias de esas funciones; conserva la logística por ser la opción predeterminada de Epoch y Anthropic.

La sensibilidad no termina ahí. La matriz de p. 30 muestra 1.39x cuando se incluyen Anthropic y otros modelos públicos bajo una convención mixta de fechas; y 1.09x para todos los modelos públicos con fechas públicas. Son configuraciones diferentes, no una sustitución directa del resultado principal.

**Resultado:** 1.9x es una estimación condicionada por la calibración, la distribución asumida de dificultad, el conjunto de modelos y las convenciones de fecha. No es un hecho físico absoluto ni una medida directa de impacto real.

## 5. Dictamen provisional

**Sustentado:** el periodo y alcance del encargo; su distinción frente al programa anunciado el 15 de octubre; la cancelación del componente de verificación de cómputo; las facultades de redacción; las respuestas AEF-1 citadas; la participación de Claude; las categorías de clasificación de entrevistas; y la sensibilidad cuantitativa de la cifra AECI.

**No establecido:** que la cancelación de la verificación de cómputo encubriera una mala asignación; que la participación de Claude introdujera sesgo sistemático; que 1.9x describa sin incertidumbre el progreso real de capacidades; o que exista una actualización del 25 de noviembre en el PDF de 51 páginas consultado.

**Clasificación global:** PARCIALMENTE SUSTENTADO. El informe permite describir hallazgos y limitaciones de forma trazable; no permite reproducir públicamente todo el análisis ni verificar de forma independiente los datos internos redactados.

## 6. Separación de ejecución, revisión manual y no demostrado

| Capa | Estado |
|---|---|
| Registro del documento, extracción de afirmaciones y clasificación semántica de esta muestra | REVISIÓN DOCUMENTAL HUMANA; no se presenta como salida automática del adaptador. |
| Importación estructural mediante DOCUMENTARY-CASE-IMPORT-ADAPTER-001 | NO DEMOSTRADO para este expediente. |
| Persistencia SQLite, hashes de fuentes y trazabilidad de esta muestra | NO DEMOSTRADO para este expediente. |
| Verificación independiente de datos internos, entrevistas originales y evidencia redactada de Anthropic | NO REALIZADA / NO DISPONIBLE públicamente. |
| Reproducción de todos los cálculos AECI de METR | NO REALIZADA. Se revisaron las sensibilidades publicadas, no los datos internos ni el notebook completo. |

El repositorio y los informes de pruebas del adaptador no autorizan a afirmar que este caso concreto fue importado, hasheado o procesado automáticamente. La existencia de una capacidad técnica general no demuestra su ejecución en cada expediente.

## 7. Nota de versión y actualización

El PDF de 51 páginas consultado contiene en p. 50 una entrada de **6 de noviembre de 2026**: elimina notas residuales de plantilla y corrige AEF-1, ítem 1.1, de “Yes” a “No”. La versión web consultada conserva el mismo ajuste en el contenido disponible. No se encontró una entrada del **25 de noviembre de 2026** en el PDF ni una nota verificable que permita atribuir esa fecha a una actualización de este informe. Si aparece una versión distinta, deberá archivarse por separado con URL, fecha de consulta y diferencias de contenido.

## 8. Límites y uso público

- Revisión de escritorio de un informe público de METR; no se inspeccionaron los datos internos de Anthropic.
- No se reprodujeron entrevistas, encuestas, modelos, análisis estadísticos ni notebooks.
- Las cifras se atribuyen a METR y a las configuraciones descritas por METR.
- S1 y S2 son versiones del mismo informe, no fuentes independientes entre sí.
- Esta demostración no acredita que METR o Anthropic hayan contratado, aprobado o respaldado SIEA.
- No usar sus logotipos como aval.

**Uso permitido:** presentar como demostración de método sobre un informe público, con fecha de corte, atribución y límites visibles.

---

**Principio de cierre:** estimación ≠ constante física. Ausencia de verificación ≠ prueba de incumplimiento. Transparencia de redacciones ≠ reproducibilidad pública. Control editorial ≠ autoridad ilimitada de publicación. Registro íntegro ≠ contenido verdadero.
