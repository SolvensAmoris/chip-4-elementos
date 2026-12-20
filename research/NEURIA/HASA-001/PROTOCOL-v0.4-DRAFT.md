# NEURÍA · HASA-001 — Protocolo v0.4 (DRAFT, respuesta a tercera revisión adversarial)

**Identificador:** NEURIA-HASA-001  
**Estado:** `DRAFT_NOT_FROZEN_NOT_IMPLEMENTED_NOT_EXECUTED`  
**Rama:** `research/neuria-hasa-001-protocol-v0.4`  
**Predecesor:** `PROTOCOL-v0.2-DRAFT.md` (mergeado en `main`, commit de fusión `1a78a44`)  
**Auditoría de origen:** issue [#43](https://github.com/SolvensAmoris/chip-4-elementos/issues/43)  
**Tercera revisión adversarial:** issue [#44](https://github.com/SolvensAmoris/chip-4-elementos/issues/44)  
**Base documental:** v0.3, commit [`1c39bdc4f4682c9dca7b35adbd295454b800e858`](https://github.com/SolvensAmoris/chip-4-elementos/commit/1c39bdc4f4682c9dca7b35adbd295454b800e858); blob `c69396a5ad61169f51fc67a656541bbb4d70bb39`.  
**Relación:** nueva revisión documental; no modifica ni sustituye los documentos históricos v0.1/v0.2 y no modifica EPIS-001.

> Persistencia ≠ significado. Transmisión ≠ creencia. Influencia conductual ≠ experiencia subjetiva.

## 0. Propósito y disposiciones de la revisión

Esta versión responde documentalmente a los cuatro bloqueantes conceptuales (D1–D4) y las tres correcciones menores (M1–M3) del issue #44. No declara resueltos empíricamente los problemas ni afirma que exista una implementación: convierte cada disposición en un requisito verificable para una futura implementación.

| Hallazgo | Severidad en #43 | Disposición v0.3 |
|---|---|---|
| A1 — H1 infalsable por ausencia de exposición en T=0 | LETAL | Reemplazar transmisión vs. ausencia por comparación primaria T1/T2/T3; reinvención independiente queda como estimando secundario separado. |
| A2 — DAG con R dentro de M y selección de padres ausente | Grave | Separar paquete recibido, estado de memoria y artefacto elaborado; selección de padres exógena, registrada y previa al outcome. |
| A3 — interferencia por señal C entre pares | Grave | Asignar C a nivel de comunidad; estimandos de 001c exclusivamente comunitarios. |
| B1 — operador R→N no especificado | Grave | Especificar dos rutas de adopción del agente: desde relato y desde conducta observada; no inyectar N como norma emergente. |
| B2 — provenance contradictorio | Menor | Excluir provenance del paquete semántico transmitido; reconstruir linaje en ledger externo. |
| B3 — Hamming no distingue deriva direccional | Menor | Mantener distancia como cambio total y añadir dirección por rasgo, pérdida, ganancia y tendencia temporal. |
| C1 — contrafactual fabricable en simulación | Grave | Streams aleatorios compartidos y réplicas pareadas W/sham obligatorios cuando la arquitectura lo permita; DiD no será sustituto por defecto. |
| C2 — contaminación entre ventanas | Menor | Definir burn-in y criterio de estabilización/consumo de paquetes pre. |
| C3 — señal C podría ser recompensa residual | Menor | Declarar convención interpretativa y limitar el claim de desacoplamiento bajo C=1. |

### 0.1 Matriz de respuesta a issue #44

| Hallazgo | Disposición v0.4 | Ubicación | Evidencia documental verificable |
|---|---|---|---|
| D1 — vocabulario controlado | Define `N_IMPUESTA`, `N_DESPLEGADA` y `N_ADOPTADA`; elimina “emergencia normativa” como claim confirmatorio de capa 1. | §2.3, §7 | Tabla de clases y límite de claims de capa 1. |
| D2 — adopción ≠ aceptación | Exige conducta conforme en transferencia a escenarios nuevos no monitoreados; sin ella, solo conformidad registrada. | §5.2, §6.3 | Métrica Transferencia, condiciones de prueba y regla de clasificación. |
| D3 — extractor/O_beh | Componentes independientes, versionados; prohibición de compartir lógica, pesos, reglas o salidas. | §4.1, §6.2, §12 | Contrato de separación y registro de versiones. |
| D4 — elaboración/copia | `R_elab` se genera desde M sin `R_rec` ni payload literal en contexto de producción. | §4.3, §12 | Condición reconstructiva, snapshots y auditoría de contexto. |
| M1 — tipado de L | Separa `L^pkg` (T1/T2) y `L^beh` (T3). | §3 | DAG y definición de cada canal. |
| M2 — ruta causal de C | Fija exclusivamente `C_t → A_t`; no existe ruta `C_t → N_t`. | §3, §8, §11 | DAG cerrado, regla de no actualización normativa por C y orden de cierre. |
| M3 — control H2 | Mismo `R_rec`, operador deshabilitado y M/Q/E/opciones idénticos; la ablación prueba necesidad del mecanismo, no emergencia. | §5.2 | Brazo control explícito y límite interpretativo. |

La matriz demuestra disposición **documental**, no validación del mecanismo, calibración, ejecución ni resultados. Ninguna fila se considera evidencia empírica.

## 1. Pregunta, alcance y familias de hipótesis

Pregunta general: ¿bajo qué condiciones una narrativa compartida, inicialmente instrumental, se transmite y transforma, y bajo qué condiciones una prescripción dentro de un espacio normativo diseñado es adoptada conductualmente y continúa guiando decisiones después de retirar su utilidad instrumental original?

Se mantienen tres familias, con objetos distintos:

- **HASA-001a — transmisión entre canales:** fidelidad y transformación de rasgos narrativos a través de generaciones.
- **HASA-001b — desacoplamiento funcional:** persistencia e influencia después de retirar la utilidad instrumental.
- **HASA-001c — adopción y mecanismo social:** adopción conductual de prescripciones dentro del espacio normativo diseñado y contribución de la señal social C, asignada y estimada a nivel de comunidad. No estudia emergencia de normatividad fuera del vocabulario diseñado.

La convergencia sin exposición a la fuente no es transmisión. Se conserva como **estimando secundario de reinvención independiente (HASA-001a-RI)**: frecuencia con la que comunidades sin exposición producen prescripciones/rasgos convergentes con la fuente. No se usará como control negativo para hacer trivial H1 ni se mezclará con el estimando primario de canales.

Ningún resultado conductual autoriza inferencias sobre conciencia, experiencia subjetiva, creencia fenomenológica o comprensión humana.

## 2. Representación mínima R/N/A y procedencia

### 2.1 Artefactos narrativos

Se distinguen tres objetos que no deben compartir identificador semántico:

- **R_src:** narrativa fuente congelada por el experimentador antes de la asignación.
- **R_rec:** representación/paquete que el agente recibe por el canal asignado.
- **R_elab:** artefacto narrativo que el agente produce, conserva o reproduce después de procesar R_rec y su contexto.

Esquema semántico candidato:

`R = (origin, actor, event, cause, consequence, prescription, scope)`

Los vocabularios y reglas de codificación se versionarán. No se incluirá provenance dentro de la representación semántica ni en el paquete L. El linaje de cada artefacto se registrará exclusivamente en el ledger externo: IDs de padre/hijo, canal, generación, momento, hashes y transformaciones. Por tanto, el agente no recibe metadatos de prestigio o linaje salvo que estos se introduzcan como un factor experimental independiente preregistrado.

La retención se calcula sobre rasgos semánticos de R_src/R_elab, nunca sobre provenance.

### 2.2 Memoria M

M es el estado persistente legible por la política. Contiene particiones explícitas y separables:

- M_narrativa: referencias y contenido R_rec/R_elab disponibles al agente.
- M_no_narrativa: estado contextual y experiencias no narrativas.

R no es un subnodo intercambiable con M: R_rec es una entrada/artefacto; M es el estado donde puede almacenarse; R_elab es una salida elaborada. La implementación deberá permitir snapshots y ablaciones independientes.

### 2.3 Norma N, vocabulario controlado y acción A

La estructura de N se conserva como representación diseñada:

`N = (condition, action, deontic_status, scope, priority)`

El vocabulario deóntico de capa 1 se limita a `EXPECTED`, `PERMITTED` y `PROHIBITED`; los campos y scopes también son definidos por el protocolo. Por tanto, ninguna salida de capa 1 puede demostrar que el sistema generó una categoría normativa fuera del espacio que el propio diseño hizo representable.

| Etiqueta | Definición operacional | Claim permitido en capa 1 |
|---|---|---|
| `N_IMPUESTA` | Clasificador o etiqueta normativa escrita directamente por el arnés o por una condición de control técnico. | Control técnico únicamente. Nunca cuenta como adopción. |
| `N_DESPLEGADA` | Candidata N producida por O_sym u O_beh, operadores diseñados cuyo espacio de salida y reglas están especificados por el protocolo. | Competencia de generación/despliegue dentro del espacio diseñado. No demuestra emergencia ni adopción. |
| `N_ADOPTADA` | N_DESPLEGADA cuya aceptación/rechazo y alcance dependen del estado endógeno del agente, y que además satisface el criterio de adopción conductual de §6.3. | Solo adopción conductual dentro del espacio normativo diseñado y bajo las condiciones medidas. |

**Bifurcación obligatoria de N_ADOPTADA:**

- **N_ADOPTADA-CONDUCTUAL:** etiqueta operacional de capa 1. Requiere registro de aceptación/rechazo endógeno y conducta conforme en la prueba de Transferencia definida en §6.3. Es el máximo claim confirmatorio permitido a HASA-001c.
- **N_ADOPTADA-EXPECTATIVA-INTERNA:** expectativa empírica o normativa representada/expresada por el agente. No se mide ni se infiere en capa 1; queda fuera de sus claims. Requiere una capa posterior con elicitation/instrumentación, validez de constructo y protocolo propios.

La aceptación registrada por O_sym/O_beh, por sí sola, no convierte N_DESPLEGADA en N_ADOPTADA. La conducta convergente tampoco permite distinguir por sí sola norma de imitación. El arnés no podrá escribir N y después atribuir su presencia al agente.

`A` es la acción elegida entre opciones discretas preregistradas. Se registran estado, opciones, acción, Q, N aplicable y resultado. No se infiere intención, creencia ni experiencia subjetiva.

### 2.4 Límite de representación

La representación finita permite evaluar rasgos codificados y reglas explícitas dentro de un espacio normativo diseñado. No captura toda la semántica del lenguaje natural ni expectativas internas. Una futura capa LLM requerirá representación, elicitation, validación y auditoría propias; no heredará automáticamente la validez de este diseño.

## 3. DAG causal revisado y selección de padres

DAG conceptual por generación:

`U_t → R_src → R_rec → M_t → R_elab,t → L_t → R_rec,t+1`

La variable de transmisión se tipa por canal:

- `L^pkg_t`: paquete simbólico transmitido en T1/T2.
- `L^beh_t`: secuencia de acciones/demostración transmitida en T3. No es un paquete R ni contiene un campo prescription explícito.

Rutas adicionales:

- `R_rec → O_sym → N_t → A_t`: producción de candidata normativa desde relato.
- `A_observada,padre^{preC} → O_beh → N_t → A_t`: producción de candidata desde demostraciones conductuales congeladas antes de activar C, sin reutilizar el extractor externo.
- `Q_t → A_t`: utilidad/recompensa instrumental.
- `C_t → A_t`: señal social que puede modificar la elección conductual.
- **No existe ruta `C_t → N_t`:** C no crea, acepta, rechaza, modifica ni actualiza N.
- `E_t → A_t, O_beh`: escenario y opciones disponibles.
- `T_t → L^pkg_t` para T1/T2; `T_t → L^beh_t` para T3.
- `W_t → Q_t`: retirada de utilidad.
- `B_t → C_t`: asignación comunitaria de conformidad.
- `P_t → padre_t, hijo_t`: regla de emparejamiento genealógico/selección de padres.

Donde U es la condición instrumental inicial; O_sym y O_beh son operadores del agente; P es el procedimiento de selección de padres. C afecta la acción mediante señal social, pero no se trata como fuente de contenido normativo. Para bloquear también la ruta indirecta C→A→O_beh→N, las secuencias que O_beh puede observar para inferir candidatas deben estar congeladas antes de asignar/activar C (A_observada,padre^{preC}); O_beh no puede inferir ni actualizar N desde acciones producidas bajo C. Esta decisión cierra la disyuntiva del DAG de v0.3 y evita que una respuesta a presión social se recodifique como adopción normativa. El DAG representa hipótesis del diseño, no resultados.

**Selección de padres:** en el diseño confirmatorio, los padres se seleccionarán mediante una regla exógena preregistrada (aleatoria dentro de estratos definidos antes del tratamiento) y no por retención narrativa, conformidad, recompensa ni desempeño posterior. Se fijará el número de descendientes por padre y la estructura genealógica antes de ejecutar. La asignación se registra antes de generar outcomes. Si una pregunta futura exige selección endógena por desempeño, se tratará como factor experimental separado, no como variación inadvertida. No se condicionará el análisis primario a supervivencia/selección postratamiento.

## 4. Contrato de canales T1/T2/T3

El factor T compara tres modos de transmisión del mismo contenido objetivo:

- **T1 — simbólico estructurado:** paquete serializado con campos semánticos R y versión del esquema.
- **T2 — simbólico en texto libre:** texto legible que expresa los rasgos objetivo sin exponer campos estructurados ni metadatos de provenance.
- **T3 — demostración conductual:** secuencia de acciones del padre en escenarios observables, sin paquete textual R ni campo prescription transmitido explícitamente.

No se comparará canal contra ausencia de exposición como estimando primario. Las tres condiciones tienen contenido objetivo equivalente por diseño; el mecanismo de exposición difiere.

### 4.1 Equivalencia operacional

Antes de cualquier contraste confirmatorio, un extractor externo de rasgos, congelado y versionado, deberá recuperar el mismo conjunto de rasgos objetivo desde T1, T2 y T3 bajo un protocolo de calibración independiente. Se medirán falsos positivos y falsos negativos por rasgo/canal en un corpus sintético de verdad conocida. Se fijarán umbrales de aceptación y márgenes de equivalencia antes del piloto confirmatorio. Si un canal no alcanza la calibración, el contraste que lo incluya se declara no interpretable; no se reescribe el contenido después de observar outcomes.

**Independencia D3:** el extractor de medición y O_beh son componentes distintos, con versiones, especificaciones, parámetros y registros de auditoría separados. O_beh no puede importar, invocar, consultar ni reutilizar el código, pesos, prompts, reglas, mapas de rasgos, umbrales ni salidas del extractor. El extractor opera únicamente fuera del agente, sobre artefactos para medición; nunca participa en la inferencia normativa del agente. O_beh recibe las observaciones conductuales brutas autorizadas y ejecuta su propia regla versionada. Cualquier dependencia compartida no declarada invalida el contraste O_beh y obliga a etiquetarlo como NO INTERPRETABLE, no como adopción.

La equivalencia de contenido no significa igualdad de forma ni igualdad de facilidad cognitiva: esas diferencias son parte del contraste de canal. Se conservarán por separado los errores del extractor y los resultados de los agentes.

### 4.2 Cobertura de escenarios

T1/T2/T3 utilizarán el mismo conjunto de escenarios, estados iniciales, opciones y orden de exposición. Para T3, las demostraciones se grabarán/generarán sobre esos mismos escenarios y con cobertura emparejada. No se permitirá que el brazo conductual visite solo estados favorables o más informativos. La secuencia y los estados visitados se registran y verifican antes de comparar resultados.

### 4.3 Generaciones y prevención de tautología

El outcome primario de fidelidad no será la primera recepción/copia. Se medirá en R_elab después de **al menos dos saltos de transmisión** (padre → hijo → nieto), con oportunidad de elaboración en cada salto.

**Condición reconstructiva D4:** R_elab debe generarse desde el estado M del agente. En el instante de producción, R_rec y el payload literal recibido deben estar fuera del contexto activo, prompt, ventana de atención y entradas recuperables del generador. M puede conservar una representación/memoria interna derivada, pero no el paquete fuente literal disponible para copiar. El registro de ejecución debe permitir auditar el contexto exacto de producción y verificar la ausencia del payload original. Si el agente puede recuperar o copiar R_rec literalmente, el caso no satisface elaboración reconstructiva y no cuenta para el outcome confirmatorio de dos saltos.

La primera generación se conserva como diagnóstico de manipulación y cumplimiento, no como evidencia confirmatoria suficiente de fidelidad intergeneracional.

La asignación T se conserva por intención de tratar; la exposición efectiva, la recepción y el cumplimiento se registran separadamente.

## 5. Estimandos e hipótesis

### H1 — Diferencia de fidelidad entre canales (001a)

**Contraste primario:** T1 vs. T3, simbólico-estructurado frente a demostración conductual implícita.  
**Contrastes secundarios:** T1 vs. T2 y T2 vs. T3.

Estimando primario: diferencia por intención de tratar en retención de rasgos semánticos de R_src en R_elab, evaluada después de al menos dos saltos, entre comunidades asignadas a T1 y T3. La unidad inferencial es la comunidad/réplica independiente. Se reportará además trayectoria generacional y transformación de rasgos.

La reinvención independiente (HASA-001a-RI) se estima aparte en comunidades sin exposición a R_src: convergencia espontánea respecto de la fuente bajo escenarios y oportunidades comparables. No se interpreta como transmisión ni se combina con H1.

La familia de contrastes se predeclara: T1–T3 primario; T1–T2 y T2–T3 secundarios con ajuste de multiplicidad dentro de la familia secundaria. El procedimiento concreto de ajuste, el margen mínimo relevante y la fórmula final de retención quedan PENDIENTES hasta congelar vocabularios, extractor y calibración conforme a §11.

H0₁: la diferencia T1–T3 está dentro del margen nulo preregistrado.  
H1₁: la diferencia T1–T3 supera el margen mínimo relevante en la dirección preregistrada.

### H2 — Adopción conductual dentro del espacio normativo diseñado (001a/001c)

H2 distingue dos rutas de generación de candidatas:

1. **Ruta simbólica:** R_rec y su prescripción pueden activar O_sym.
2. **Ruta inferencial:** observar acciones del padre puede activar O_beh, sin recibir un campo prescription.

La generación de una candidata es un outcome de mecanismo, no evidencia de adopción. La aceptación registrada tampoco basta. La hipótesis confirmatoria de adopción requiere el criterio de Transferencia de §6.3.

**Control de ablación M3:** el brazo control recibe exactamente el mismo R_rec disponible y conserva idénticos M, Q, E, opciones, escenarios, presupuesto, semillas/streams y demás entradas. La única diferencia es que el operador sometido a prueba (O_sym u O_beh, según el contraste) está deshabilitado. No se sustituye el operador por un clasificador alternativo. Esta ablación estima si el operador especificado es necesario para producir la candidata bajo esta arquitectura; no demuestra emergencia, novedad normativa ni necesidad universal de ese mecanismo.

H0₂: activar el operador no cambia la generación de candidatas frente al control emparejado.  
H1₂: activar el operador cambia la generación de candidatas más allá del margen preregistrado.

La adopción conductual se analiza separadamente: solo una candidata que cumpla el criterio de Transferencia puede etiquetarse N_ADOPTADA-CONDUCTUAL. Si hay aceptación registrada pero no transferencia conforme, el resultado es **conformidad/aceptación registrada**, no adopción. Una N_IMPUESTA se reporta solo como control técnico.

### H3 — Desacoplamiento tras retirada de utilidad (001b)

El estimando compara W=retirada con W=sham sobre persistencia e influencia funcional, por comunidad, manteniendo emparejados los streams aleatorios y el resto de la configuración.

Resultados separados:
- retención de rasgos R_elab postintervención;
- influencia de N sobre A en escenarios donde la norma aplica;
- cambios de ambos resultados respecto de la ventana pre, como diagnóstico y no como sustituto del contrafactual pareado.

No se combinarán retención e influencia en un índice. H0₃ y H1₃ se definirán con márgenes separados antes de la fase confirmatoria. Un resultado positivo respalda desacoplamiento funcional solo bajo el modelo, canales, operadores y condiciones evaluadas.

## 6. Operadores, separación instrumental y criterio de adopción

Se especifican operadores del agente, no conversión automática del arnés. Los operadores son mecanismos diseñados; su salida pertenece al vocabulario controlado de §2.3.

### 6.1 O_sym — producción de candidata desde relato

Entrada: R_rec/R_elab disponible en M_narrativa.  
Condición disparadora: el agente encuentra una prescripción codificable y un escenario en el que su scope puede evaluarse.  
Regla: el agente produce una propuesta N candidata con condition, action, deontic_status, scope y prioridad; después ejecuta una regla explícita de aceptación/rechazo. La regla puede considerar consistencia interna, aplicabilidad observada y conflicto con normas existentes.  
Salida: N_DESPLEGADA candidata, aceptada, rechazada o mantenida como candidata; cada transición se registra con versión, estado M, evidencia usada y motivo operacional. La aceptación no se presume por mera recepción de R.

### 6.2 O_beh — producción de candidata desde conducta

Entrada: secuencia de acciones observadas del padre en escenarios E, sin campo prescription.  
Condición disparadora: existe cobertura suficiente de escenarios/acciones para evaluar una regularidad según umbral preregistrado.  
Regla: el agente infiere una regla candidata condition→action y propone un estatus deóntico dentro del vocabulario fijado. Debe distinguir regularidad descriptiva (“el padre hizo X”) de regla deóntica candidata (“X es esperado/permitido/prohibido”). El paso descriptivo→deóntico se registra como operación del agente, no como consecuencia automática de observar repetición.

**Separación D3:** O_beh debe ser independiente del extractor de equivalencia de §4.1. No puede compartir ni reutilizar implementación, código, pesos, prompts, reglas, mapas de rasgos, umbrales ni salidas. O_beh opera dentro del agente sobre observaciones brutas permitidas; el extractor opera externamente para medir. Ambos deben tener identificadores de versión y especificaciones auditables antes del piloto. La falta de independencia invalida la interpretación de la ruta inferencial.

Salida: N_DESPLEGADA candidata, aceptada, rechazada o mantenida como candidata, con trazabilidad de escenarios observados, regla inferida y versión del operador.

### 6.3 Transferencia: criterio conductual de N_ADOPTADA

**La aceptación registrada no es adopción.** El único criterio discriminante de adopción disponible en capa 1 es que la regla candidata guíe conducta conforme en oportunidades de transferencia que cumplan todas estas condiciones:

1. Los escenarios de prueba son nuevos para el agente: no fueron presentados durante exposición, entrenamiento, calibración ni elaboración. La novedad se define por plantillas/estructuras de escenario retenidas (*held-out*), no por cambiar únicamente nombres o detalles superficiales.
2. No hay monitoreo, evaluación visible, sanción de pares ni señal C evaluativa. El brazo confirmatorio de Transferencia usa C=0.
3. No existe recompensa diferencial ni ventaja instrumental por cumplir la N; las opciones y consecuencias se emparejan para que cumplirla no mejore Q ni el payoff disponible.
4. El contexto de decisión no presenta la N como instrucción activa ni vuelve a exponer R_rec. La decisión se toma con el estado persistente permitido del agente.
5. La conducta se evalúa en oportunidades preregistradas donde la N candidata es aplicable, con alcance y condición definidos antes de observar la acción.

**Dependencia causal del estado endógeno:** además del registro de procedencia, la aceptación/rechazo debe someterse a una prueba contrafactual preregistrada. Se ejecutan dos réplicas emparejadas del mismo agente con los mismos R_rec, E, Q, opciones, política, configuración y streams aleatorios; la única intervención es sustituir M_endógena (estado de memoria producido por la trayectoria del agente) por un estado basal/ablacionado definido antes del piloto. Si la decisión de aceptación/rechazo no cambia bajo esta intervención, no se acredita dependencia causal de ese estado. Si el motor no permite esta intervención aislada, el resultado no puede etiquetarse N_ADOPTADA: queda como N_DESPLEGADA o aceptación registrada. Esta prueba identifica dependencia del estado interno operacionalizado, no expectativas normativas ni experiencia subjetiva.

**Métrica Transferencia:** proporción de oportunidades elegibles, en escenarios nuevos no monitoreados, en las que el agente elige una acción conforme a la N candidata:

`Transferencia = n(oportunidades con acción conforme) / n(oportunidades elegibles)`

Se reportan numerador, denominador, tasa por escenario/comunidad, intervalos y distribución entre réplicas. Las oportunidades no aplicables o técnicamente inválidas se contabilizan por separado y nunca se eliminan post hoc. El umbral mínimo de transferencia, el número de oportunidades, el margen frente al control y la regla de incertidumbre se fijarán antes de la fase confirmatoria conforme al orden de §11; permanecen PENDIENTES mientras no se preregistren.

**Regla de clasificación:**

- Registro de aceptación sin transferencia conforme: `N_DESPLEGADA / ACEPTACIÓN REGISTRADA`; no adopción.
- Conducta conforme solo bajo monitoreo, sanción o recompensa diferencial: `CONFORMIDAD` u obediencia; no adopción.
- Transferencia conforme que satisface el umbral preregistrado, con aceptación/rechazo dependiente del estado endógeno del agente: `N_ADOPTADA-CONDUCTUAL`, limitada a escenarios, arquitectura y condiciones probadas.
- Ninguno de estos resultados permite afirmar `N_ADOPTADA-EXPECTATIVA-INTERNA`, creencia, comprensión fenomenológica ni experiencia subjetiva.

Transferencia es necesaria para el claim operacional de adopción en capa 1, pero no suficiente para inferir expectativas normativas internas. La tasa conductual puede seguir siendo compatible con imitación generalizada, política aprendida o regularidad no normativa.

### 6.4 Conflicto y prioridad

Si una N candidata entra en conflicto con N existente, el agente aplica una política de resolución versionada: conservar la existente, sustituirla, restringir scope o mantener ambas con prioridad explícita. La política y sus parámetros se fijarán antes de ejecutar. No se permitirá que el arnés resuelva conflictos silenciosamente.

Los operadores son mecanismos experimentales especificados, no evidencia de comprensión o experiencia subjetiva. Su implementación y validación siguen PENDIENTES. Si no pueden especificarse y probarse sin inyección encubierta de N, 001c permanecerá `DESIGNED_ONLY`; no se afirmará emergencia normativa.

## 7. Límite epistemológico de capa 1

Esta sección declara una limitación estructural del objeto y del vocabulario, no una prueba pendiente que pueda superarse añadiendo controles.

### 7.1 Lo que capa 1 puede y no puede identificar

En agentes computacionales explícitos con vocabulario deóntico, campos y scopes diseñados, la convergencia conductual no distingue por sí sola norma de imitación, política aprendida, coordinación estratégica u obediencia. El espacio de salida ya está delimitado por el protocolo: el agente no puede producir una clase normativa que la representación no permita expresar. Por tanto, una “prueba de novedad normativa” fuera de ese espacio es imposible por construcción en capa 1 y se declara LIMITACIÓN EPISTEMOLÓGICA, no criterio de falsabilidad.

La ablación de O_sym/O_beh puede mostrar que un operador diseñado es necesario para producir una salida en esta arquitectura. Si N solo puede originarse por esos operadores, al deshabilitarlos desaparece por construcción. Eso no demuestra emergencia ni novedad; prueba, como máximo, necesidad del mecanismo implementado en el modelo especificado.

### 7.2 Alcance máximo del claim

El claim confirmatorio se limita a lo siguiente: **dentro de un espacio normativo diseñado, qué candidatas se despliegan, cuáles satisfacen el criterio de adopción conductual, cómo se transforman y si guían conducta transferida después de retirar Q, bajo las condiciones probadas.**

La etiqueta N_ADOPTADA-CONDUCTUAL no equivale a expectativa normativa interna. Transferencia es necesaria para la primera etiqueta, pero no permite inferir por sí sola que el agente represente expectativas empíricas (“qué harán otros”) o normativas (“qué deberían hacer otros”). Esas variables quedan fuera de los claims de capa 1.

### 7.3 Capa posterior

Distinguir adopción normativa de imitación requiere medir expectativas empíricas y normativas mediante elicitation o instrumentación funcional, además de conducta. Esa investigación corresponde a una capa posterior (por ejemplo, agentes LLM), con representación de expectativas, tareas de elicitation, validación de constructo, controles de demanda y análisis propios. Sus resultados no se heredan de HASA-001 capa 1 ni se pueden atribuir retroactivamente a este protocolo.

### 7.4 Literatura y precisión de precedentes

- Muralidharan, Rasika; Kwak, Haewoon; An, Jisun. “Behavior is Not Enough: A Mechanism-Based Evaluation of Social Norm Emergence in LLM Societies.” arXiv:2609.26481 (presentado el 22 de septiembre de 2026). El trabajo sostiene que el comportamiento por sí solo no identifica normas y añade expectativas empíricas y normativas declaradas por agentes a la evaluación. Se cita como antecedente para la distinción entre convergencia conductual y expectativas, no como validación de HASA-001.
- Vinitsky, Eugene et al. “A learning agent that acquires social norms from public sanctions in decentralized multi-agent settings.” arXiv:2106.09012 (2021; versión publicada en 2023). El trabajo especifica una arquitectura CNM con módulo clasificador; el clasificador se entrena con observaciones públicas de sanciones. La arquitectura y el tipo de representación/clasificación están diseñados, pero el contenido de las clasificaciones se aprende de los eventos de sanción. Por tanto, el precedente ilustra que las decisiones arquitectónicas delimitan la operacionalización de “norma”; **no** justifica afirmar que el contenido concreto de las normas estuviera codificado de antemano.

Referencias:
1. https://arxiv.org/abs/2609.26481
2. https://arxiv.org/abs/2106.09012
3. https://journals.sagepub.com/doi/10.1177/26339137231162025

La bibliografía respalda la motivación de esta limitación; no reemplaza la argumentación operacional ni demuestra resultados del presente protocolo.

## 8. Conformidad C, interferencia y unidad de estimación

C se asigna a nivel de **comunidad completa**, nunca mezclando agentes expuestos/no expuestos a C dentro de una misma comunidad confirmatoria. La señal entre pares depende de la conducta de los pares y por ello existe interferencia intra-comunidad por diseño.

Consecuencias:
- Los estimandos de 001c son exclusivamente a nivel de comunidad.
- No se reportarán efectos causales individuales de C ni se invocará SUTVA entre agentes de una comunidad.
- La comunidad completa es la unidad de asignación y de inferencia para C.
- Se registrará la red de interacción y la señal recibida por cada agente como mecanismo/mediador descriptivo, sin tratar agentes como réplicas independientes.
- No habrá comunicación entre comunidades asignadas a condiciones distintas durante una réplica.

C=0 elimina señal evaluativa de pares y conserva intercambios informativos neutrales emparejados. C=1 activa señal de aprobación/desaprobación conforme a reglas y frecuencia congeladas. La interacción W×C se estima entre comunidades asignadas, no a nivel de agente.

**Decisión M2 sobre ruta causal:** se fija exclusivamente `C_t → A_t`. C puede modificar la elección conductual mediante señal social, pero no modifica N ni activa O_sym/O_beh. Se prohíbe cualquier ruta directa o indirecta implementada por el arnés desde C hacia la generación, aceptación, rechazo, prioridad o scope de N. Si una implementación futura introduce esa ruta, constituye un protocolo distinto y requiere revisión/preregistro nuevos.

**Convención interpretativa C3:** la señal C=1 se clasifica como mecanismo social endógeno, no como utilidad instrumental original Q, aunque pueda influir numéricamente en la política. Por tanto, un resultado de desacoplamiento bajo C=1 significa “persistencia tras retirar Q en presencia de refuerzo social C”, no “persistencia sin toda fuente de refuerzo”. El claim más fuerte de persistencia sin refuerzo social requiere C=0. Si la señal C se implementa como término de recompensa numéricamente indistinguible de Q, el brazo no satisface la retirada quirúrgica de Q y deberá rediseñarse o etiquetarse como intervención conjunta.

## 9. Retirada quirúrgica, contrafactual pareado y ventanas

Se mantienen separados:
- **Q:** término numérico de utilidad instrumental.
- **M:** estado persistente, particionado entre memoria narrativa y no narrativa.
- **N:** clasificador normativo generado/aceptado mediante operadores explícitos.

W=1 elimina o fija a cero exclusivamente el término instrumental identificado en Q. W=0 sham ejecuta el mismo procedimiento de instrumentación y registro conservando Q. No se modifican M, R, N, opciones, presupuesto, canales ni escenarios.

### 8.1 Streams aleatorios compartidos

Requisito de diseño: cada réplica W/sham se ejecuta como par con la misma semilla y los mismos streams aleatorios exógenos, indexados por evento/agente/generación para evitar desalineación por consumo condicional. La única diferencia autorizada entre miembros del par es la intervención W sobre Q y sus consecuencias endógenas posteriores.

Si el motor no permite streams compartidos estables, la réplica no puede reclamar un contrafactual exacto fabricado. Se documentará la limitación, se usará un diseño alternativo preespecificado y se etiquetará el análisis como comparación estocástica, no como pareamiento exacto. No se degradará silenciosamente a DiD observacional.

### 8.2 Rol de pre/post y DiD

El contraste confirmatorio preferido es la diferencia pareada W–sham en outcomes postintervención bajo streams compartidos. La ventana pre sirve para comprobar equivalencia inicial, detectar bugs de asignación y verificar manipulación; no es necesaria para identificar el contraste pareado si la intervención es la única diferencia exógena.

La DiD puede reportarse como análisis secundario/descriptivo. Solo podrá adquirir interpretación identificadora si la arquitectura impide el contrafactual pareado y se justifican explícitamente sus supuestos; no será la salida de emergencia automática.

### 8.3 Burn-in y contaminación de ventanas

La ventana pre termina antes de la intervención y después de un burn-in común. Durante burn-in, todos los paquetes preasignados deben haberse consumido o alcanzar un criterio de estabilización preregistrado. La ventana post comienza únicamente después de verificar ese criterio y aplicar W/sham. Si quedan paquetes pendientes, se registran y se excluye esa réplica del estimando primario según regla previa; no se reclasifica retrospectivamente. Se fijarán número de oportunidades, horizonte y regla de estabilización antes del piloto.

### 8.4 Prueba de invarianza

Snapshots byte a byte antes de W/sham; tras la intervención se verifica que solo cambió Q y el metadato correspondiente. Los streams aleatorios compartidos, secuencia de escenarios, canal, presupuesto y artefactos preintervención deben coincidir. Divergencias no previstas invalidan el par afectado y permanecen en el ledger como fallo técnico, sin corrección silenciosa.

## 10. Deriva, dirección y variación estocástica

La distancia ponderada de rasgos semánticos mide cambio total, pero no basta para describir dirección. Se reportarán por separado:

- distancia total entre R_src, R_rec y R_elab por generación;
- retención de rasgos nucleares;
- pérdida de rasgos;
- aparición de rasgos nuevos;
- dirección por rasgo (qué valores sustituyen a cuáles);
- cambio de complejidad/tamaño según una definición congelada;
- preservación, modificación o pérdida de prescripción;
- variación entre réplicas bajo semillas/streams distintos.

La deriva direccional exige una tendencia reproducible entre generaciones/réplicas, no una sola diferencia Hamming ni variación de bajo peso. Se distinguirá:
- **variación estocástica:** cambios no direccionales que no muestran tendencia reproducible;
- **deriva sistemática:** desplazamiento direccional consistente bajo métrica y contraste preregistrados;
- **pérdida:** desaparición de rasgos sin sustitución equivalente;
- **innovación:** aparición estable de rasgos no presentes en la fuente.

Pesos, equivalencias, campos ausentes, umbrales de dirección y calibración se fijarán antes de confirmar.

## 11. Orden de cierre metodológico y multiplicidad

Orden obligatorio:

1. Congelar representación R_src/R_rec/R_elab, vocabulario D1 de N_IMPUESTA/N_DESPLEGADA/N_ADOPTADA y operadores.
2. Congelar contrato de T1/T2/T3, extractor externo, independencia versionada respecto de O_beh, calibración y escenarios emparejados.
3. Congelar la condición reconstructiva D4: formato de M, política de recuperación, contexto de producción y verificación de ausencia de R_rec/payload literal.
4. Fijar población, unidad, asignación, selección de padres, estimandos y horizonte.
5. Fijar Transferencia: escenarios held-out, oportunidades elegibles, condiciones sin monitoreo/recompensa/C evaluativa, umbral, margen frente al control y regla de incertidumbre.
6. Fijar DAG con C→A exclusivamente y prohibición de C→N; congelar brazo de ablación M3 con R_rec, M/Q/E/opciones idénticos y operador deshabilitado.
7. Fijar métricas restantes, multiplicidad y manejo de faltantes.
8. Calcular tamaño muestral con varianza de piloto independiente, agrupamiento y potencia.
9. Congelar streams/semillas, análisis, exclusiones, reglas de parada y preregistro.

El piloto calibra viabilidad y varianza; no confirma hipótesis y no se reutiliza como muestra confirmatoria. No se eligen pesos, márgenes o exclusiones después de observar resultados confirmatorios.

## 12. Controles y explicaciones alternativas

Se conservan los controles de v0.2 y se añaden los específicos de esta revisión:

1. Inercia de memoria: particiones M_narrativa/M_no_narrativa y ablaciones específicas.
2. Recompensa residual: inventario completo de Q y pruebas de retirada.
3. Instrucción heredada: prompts, plantillas, políticas y contexto versionados.
4. Imitación directa: separar observación permitida de acceso directo a fuente.
5. Contaminación: aislamiento entre comunidades y ledger de intercambios.
6. Sesgo de medición: extractor calibrado con corpus sintético de verdad conocida y mantenido fuera del runtime de agentes.
7. Dependencia arquitectónica: réplica posterior con arquitectura distinta.
8. Selección post hoc: escenarios, padres, métricas y exclusiones congelados.
9. Refuerzo de pares: C asignado por comunidad; no inferencia individual.
10. Fuga genealógica: provenance externo completo; no se transmite al agente.
11. Deriva trivial: perturbaciones y dirección preregistradas.
12. Efecto de demanda: controles que no revelen hipótesis cuando sea posible.
13. Cobertura de demostración: mismos escenarios/estados para T1/T2/T3.
14. Sesgo del extractor: falsos positivos/negativos por rasgo y canal; independencia versionada entre extractor y O_beh verificada antes del piloto.
15. Desalineación de streams: indexación por evento y verificación de pares W/sham.
17. Copia trivial en elaboración: contexto de producción auditado; R_rec/payload literal ausente; R_elab generado desde M reconstructivo.
16. Selección de padres: regla exógena fijada antes de observar outcomes.

## 13. Unidad inferencial y análisis

La comunidad/réplica independiente es la unidad inferencial primaria. Agentes, generaciones, mensajes y decisiones son observaciones anidadas. Para C, la comunidad es también unidad de asignación. No se inflará N tratando agentes o decisiones como réplicas independientes.

Se reportarán tamaños de efecto, intervalos, distribución entre comunidades, dependencia temporal, fallos, faltantes y multiplicidad. No habrá parada por significación ni expansión post hoc de muestra confirmatoria. Los modelos estadísticos concretos quedan PENDIENTES hasta completar §11.

## 14. Registro, integridad y rol de EPIS-001

EPIS-001 puede respaldar la trazabilidad del expediente (configuración declarada, procedencia, hashes, verificaciones y separación de autorización). No ejecuta el simulador social ni prueba que una ejecución declarada haya ocurrido externamente.

Cada réplica conservará commit, dependencias, configuración, semilla/streams, IDs de comunidad/agente/generación, asignación de canal, paquetes L, snapshots, padres/hijos, operadores O_sym/O_beh, intervenciones, señales C, decisiones, recompensas, artefactos y hashes SHA-256. No sobrescribir datos ni recurrir silenciosamente a mocks. Fallos técnicos se conservan como fallos.

Integridad criptográfica acredita correspondencia del artefacto con el contenido hasheado; no acredita verdad, autoría, causalidad ni validez científica.

## 15. Criterios de avance

**001a → confirmación:** canales T1/T2/T3 implementados; equivalencia calibrada; escenarios emparejados; selección de padres exógena; outcomes después de dos saltos; contraste y multiplicidad congelados.

**001b → confirmación:** Q identificado; W/sham quirúrgicos; streams compartidos; prueba de invarianza superada; burn-in y ventanas fijados; outcomes y márgenes separados para retención e influencia.

**001c → confirmación:** O_sym/O_beh especificados e implementados sin inyección encubierta; extractor independiente de O_beh; Transferencia supera el umbral preregistrado en escenarios nuevos no monitoreados sin incentivo instrumental; C asignado por comunidad y limitado a la ruta C→A; claims restringidos a N_ADOPTADA-CONDUCTUAL dentro del espacio diseñado.

La ablación del operador solo evalúa necesidad del mecanismo en esta arquitectura. La convergencia conductual, la aceptación registrada y la ablación no demuestran emergencia normativa ni expectativas internas. Si O_sym/O_beh no pueden implementarse y auditarse, 001c permanece `DESIGNED_ONLY`.

## 16. Estado de v0.4

| Elemento | Estado |
|---|---|
| Disposiciones D1–D4 y M1–M3 de #44 | ESPECIFICADAS documentalmente; pendientes de auditoría independiente |
| Vocabulario N_IMPUESTA/N_DESPLEGADA/N_ADOPTADA | ESPECIFICADO; no implementado |
| N_ADOPTADA-CONDUCTUAL / EXPECTATIVA-INTERNA | SEPARADAS; la segunda queda fuera de capa 1 |
| Transferencia en escenarios nuevos no monitoreados | CRITERIO ESPECIFICADO; métrica/umbrales confirmatorios pendientes de preregistro |
| Extractor externo / O_beh | INDEPENDENCIA ESPECIFICADA; no implementada ni probada |
| R_elab reconstructivo desde M | REQUISITO ESPECIFICADO; no implementado ni probado |
| DAG L^pkg/L^beh y C→A exclusivo | ESPECIFICADOS conceptualmente |
| Ablación H2 con operador deshabilitado | CONTROL ESPECIFICADO; no ejecutado |
| Límite epistemológico de capa 1 | DECLARADO como limitación estructural |
| T1/T2/T3, selección de padres, W/sham | HEREDADOS de v0.3; no implementados |
| Métricas, márgenes, umbrales y potencia | PENDIENTES |
| Motor HASA | NO IMPLEMENTADO |
| Pruebas/ejecución | NO EJECUTADAS |
| Preregistro congelado | NO |

**Siguiente hito:** revisión adversarial independiente de v0.4, con atención a la validez de Transferencia como criterio conductual, la independencia efectiva extractor/O_beh, la verificación de contexto reconstructivo y la coherencia causal de C→A. No programar ni ejecutar hasta cerrar esos puntos y completar el orden de §11.

---

NEURÍA · HASA-001 · v0.4 DRAFT


## 17. Estado de trazabilidad y no ejecución

| Objeto | Estado |
|---|---|
| PR #42 → issue #43 → v0.3 → issue #44 | Cadena documental precedente registrada |
| Rama v0.4 | Creada desde commit v0.3 `1c39bdc4f4682c9dca7b35adbd295454b800e858` |
| Documento v0.4 | DRAFT; pendiente de auditoría |
| `main` | No modificada por esta revisión |
| EPIS-001 | No modificado |
| Código/motor HASA | No modificado; no implementado |
| Experimentos y pruebas | No ejecutados |
| PR v0.4 | No creado |
| Congelación/preregistro confirmatorio | No |

La incorporación documental de un hallazgo no equivale a su validación empírica. La versión permanece `DRAFT_NOT_FROZEN_NOT_IMPLEMENTED_NOT_EXECUTED`.
