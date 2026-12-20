# NEURÍA · HASA-001 — Protocolo v0.3 (DRAFT, revisión adversarial incorporada)

**Identificador:** NEURIA-HASA-001  
**Estado:** `DRAFT_NOT_FROZEN_NOT_IMPLEMENTED_NOT_EXECUTED`  
**Rama:** `research/neuria-hasa-001-protocol-v0.3`  
**Predecesor:** `PROTOCOL-v0.2-DRAFT.md` (mergeado en `main`, commit de fusión `1a78a44`)  
**Auditoría de origen:** issue [#43](https://github.com/SolvensAmoris/chip-4-elementos/issues/43)  
**Relación:** nueva revisión documental; no modifica ni sustituye los documentos históricos v0.1/v0.2 y no modifica EPIS-001.

> Persistencia ≠ significado. Transmisión ≠ creencia. Influencia conductual ≠ experiencia subjetiva.

## 0. Propósito y disposiciones de la revisión

Esta versión responde a los nueve hallazgos de la segunda revisión adversarial. No declara resueltos empíricamente los problemas: convierte las decisiones de diseño en requisitos verificables para una futura implementación.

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

## 1. Pregunta, alcance y familias de hipótesis

Pregunta general: ¿bajo qué condiciones una narrativa compartida, inicialmente instrumental, se transmite, se transforma y continúa influyendo en decisiones comunitarias después de retirar la utilidad instrumental que la originó?

Se mantienen tres familias, con objetos distintos:

- **HASA-001a — transmisión entre canales:** fidelidad y transformación de rasgos narrativos a través de generaciones.
- **HASA-001b — desacoplamiento funcional:** persistencia e influencia después de retirar la utilidad instrumental.
- **HASA-001c — mecanismo social:** contribución de la conformidad/refuerzo entre pares, asignada y estimada a nivel de comunidad.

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

### 2.3 Norma N y acción A

`N = (condition, action, deontic_status, scope, priority)`

`A` es la acción elegida entre opciones discretas preregistradas. Se registran estado, opciones, acción, Q, N aplicable y resultado. No se infiere intención.

La norma N debe originarse mediante el operador de adopción del agente descrito en §6. El arnés puede proporcionar escenarios, formatos y reglas de medición, pero no convertir silenciosamente una prescripción en un clasificador normativo y después atribuir esa conversión al agente.

### 2.4 Límite de representación

La representación finita permite evaluar rasgos codificados y reglas explícitas. No captura toda la semántica del lenguaje natural. Una futura capa LLM requerirá validación propia y no heredará automáticamente la validez de este diseño.

## 3. DAG causal revisado y selección de padres

DAG conceptual por generación:

`U_t → R_src → R_rec → M_t → R_elab,t → L_t → R_rec,t+1`

Rutas adicionales:

- `R_rec → O_sym → N_t → A_t`: adopción normativa a partir del relato.
- `A_observada,padre → O_beh → N_t`: inferencia normativa a partir de conducta observada.
- `Q_t → A_t`: utilidad/recompensa instrumental.
- `C_t → A_t` y/o `C_t → N_t`: señal social, según el mecanismo operacional finalmente implementado.
- `E_t → A_t, O_beh`: escenario y opciones disponibles.
- `T_t → L_t`: asignación del canal.
- `W_t → Q_t`: retirada de utilidad.
- `B_t → C_t`: asignación comunitaria de conformidad.
- `P_t → padre_t, hijo_t`: regla de emparejamiento genealógico/selección de padres.

Donde U es la condición instrumental inicial; O_sym y O_beh son observaciones de relato y conducta; P es el procedimiento de selección de padres. El DAG representa hipótesis del diseño, no resultados.

**Selección de padres:** en el diseño confirmatorio, los padres se seleccionarán mediante una regla exógena preregistrada (aleatoria dentro de estratos definidos antes del tratamiento) y no por retención narrativa, conformidad, recompensa ni desempeño posterior. Se fijará el número de descendientes por padre y la estructura genealógica antes de ejecutar. La asignación se registra antes de generar outcomes. Si una pregunta futura exige selección endógena por desempeño, se tratará como factor experimental separado, no como variación inadvertida. No se condicionará el análisis primario a supervivencia/selección postratamiento.

## 4. Contrato de canales T1/T2/T3

El factor T compara tres modos de transmisión del mismo contenido objetivo:

- **T1 — simbólico estructurado:** paquete serializado con campos semánticos R y versión del esquema.
- **T2 — simbólico en texto libre:** texto legible que expresa los rasgos objetivo sin exponer campos estructurados ni metadatos de provenance.
- **T3 — demostración conductual:** secuencia de acciones del padre en escenarios observables, sin paquete textual R ni campo prescription transmitido explícitamente.

No se comparará canal contra ausencia de exposición como estimando primario. Las tres condiciones tienen contenido objetivo equivalente por diseño; el mecanismo de exposición difiere.

### 4.1 Equivalencia operacional

Antes de cualquier contraste confirmatorio, un extractor de rasgos congelado deberá recuperar el mismo conjunto de rasgos objetivo desde T1, T2 y T3 bajo un protocolo de calibración independiente. Se medirán falsos positivos y falsos negativos por rasgo/canal en un corpus sintético de verdad conocida. Se fijarán umbrales de aceptación y márgenes de equivalencia antes del piloto confirmatorio. Si un canal no alcanza la calibración, el contraste que lo incluya se declara no interpretable; no se reescribe el contenido después de observar outcomes.

La equivalencia de contenido no significa igualdad de forma ni igualdad de facilidad cognitiva: esas diferencias son parte del contraste de canal. Se conservarán por separado los errores del extractor y los resultados de los agentes.

### 4.2 Cobertura de escenarios

T1/T2/T3 utilizarán el mismo conjunto de escenarios, estados iniciales, opciones y orden de exposición. Para T3, las demostraciones se grabarán/generarán sobre esos mismos escenarios y con cobertura emparejada. No se permitirá que el brazo conductual visite solo estados favorables o más informativos. La secuencia y los estados visitados se registran y verifican antes de comparar resultados.

### 4.3 Generaciones y prevención de tautología

El outcome primario de fidelidad no será la primera recepción/copia. Se medirá en R_elab después de **al menos dos saltos de transmisión** (padre → hijo → nieto), con oportunidad de elaboración en cada salto. La primera generación se conserva como diagnóstico de manipulación y cumplimiento, no como evidencia confirmatoria suficiente de fidelidad intergeneracional.

La asignación T se conserva por intención de tratar; la exposición efectiva, la recepción y el cumplimiento se registran separadamente.

## 5. Estimandos e hipótesis

### H1 — Diferencia de fidelidad entre canales (001a)

**Contraste primario:** T1 vs. T3, simbólico-estructurado frente a demostración conductual implícita.  
**Contrastes secundarios:** T1 vs. T2 y T2 vs. T3.

Estimando primario: diferencia por intención de tratar en retención de rasgos semánticos de R_src en R_elab, evaluada después de al menos dos saltos, entre comunidades asignadas a T1 y T3. La unidad inferencial es la comunidad/réplica independiente. Se reportará además trayectoria generacional y transformación de rasgos.

La reinvención independiente (HASA-001a-RI) se estima aparte en comunidades sin exposición a R_src: convergencia espontánea respecto de la fuente bajo escenarios y oportunidades comparables. No se interpreta como transmisión ni se combina con H1.

La familia de contrastes se predeclara: T1–T3 primario; T1–T2 y T2–T3 secundarios con ajuste de multiplicidad dentro de la familia secundaria. El procedimiento concreto de ajuste, el margen mínimo relevante y la fórmula final de retención quedan PENDIENTES hasta congelar vocabularios, extractor y calibración conforme a §10.

H0₁: la diferencia T1–T3 está dentro del margen nulo preregistrado.  
H1₁: la diferencia T1–T3 supera el margen mínimo relevante en la dirección preregistrada.

### H2 — Adopción normativa (001a/001c)

H2 distingue dos mecanismos:

1. **Adopción simbólica:** efecto de R_rec y su prescripción sobre la probabilidad de que el agente genere/acepte N mediante O_sym.
2. **Adopción inferencial:** efecto de observar conducta del padre sobre la probabilidad de que el agente infiera/genere N mediante O_beh, sin recibir un campo prescription.

Se comparará cada ruta con controles de contenido/escenario emparejados y con ablación del operador correspondiente. Se mantendrán R, M, Q, E y opciones constantes cuando se estime el efecto del operador. El arnés no escribirá N directamente en los agentes en las condiciones etiquetadas como adopción emergente.

H0₂: activar la oportunidad de adopción no cambia la generación/aceptación de N frente al control correspondiente.  
H1₂: la oportunidad de adopción cambia la generación/aceptación de N más allá del margen preregistrado.

El efecto de un clasificador N inyectado por el arnés, si se usa como control técnico, se reportará como **norma impuesta**, nunca como norma adoptada/emergente.

### H3 — Desacoplamiento tras retirada de utilidad (001b)

El estimando compara W=retirada con W=sham sobre persistencia e influencia funcional, por comunidad, manteniendo emparejados los streams aleatorios y el resto de la configuración.

Resultados separados:
- retención de rasgos R_elab postintervención;
- influencia de N sobre A en escenarios donde la norma aplica;
- cambios de ambos resultados respecto de la ventana pre, como diagnóstico y no como sustituto del contrafactual pareado.

No se combinarán retención e influencia en un índice. H0₃ y H1₃ se definirán con márgenes separados antes de la fase confirmatoria. Un resultado positivo respalda desacoplamiento funcional solo bajo el modelo, canales, operadores y condiciones evaluadas.

## 6. Operadores de adopción R→N: decisión B1(b)

Se especifican operadores del agente, no conversión automática del arnés. El mecanismo tiene dos rutas distintas:

### 6.1 O_sym — adopción desde relato

Entrada: R_rec/R_elab disponible en M_narrativa.  
Condición disparadora: el agente encuentra una prescripción codificable y un escenario en el que su scope puede evaluarse.  
Regla: el agente produce una propuesta N candidata con condition, action, deontic_status, scope y prioridad; después ejecuta una regla explícita de aceptación/rechazo. La regla puede considerar consistencia interna, aplicabilidad observada y conflicto con normas existentes.  
Salida: N aceptada, rechazada o mantenida como candidata; cada transición se registra con versión, evidencia usada y motivo operacional. La aceptación no se presume por mera recepción de R.

### 6.2 O_beh — adopción inferencial desde conducta

Entrada: secuencia de acciones observadas del padre en escenarios E, sin campo prescription.  
Condición disparadora: existe cobertura suficiente de escenarios/acciones para evaluar una regularidad según umbral preregistrado.  
Regla: el agente infiere una regla candidata condition→action y propone un estatus deóntico. La inferencia debe distinguir regularidad descriptiva (“el padre hizo X”) de norma (“X es esperado/permitido/prohibido”). El paso descriptivo→deóntico se registra como decisión del agente, no como consecuencia automática de observar repetición.  
Salida: N aceptada, rechazada o candidata, con trazabilidad de escenarios observados y regla inferida.

### 6.3 Conflicto y prioridad

Si una N candidata entra en conflicto con N existente, el agente aplica una política de resolución versionada: conservar la existente, sustituirla, restringir scope o mantener ambas con prioridad explícita. La política y sus parámetros se fijarán antes de ejecutar. No se permitirá que el arnés resuelva conflictos silenciosamente.

Los operadores son mecanismos experimentales especificados, no evidencia de que exista comprensión o experiencia subjetiva. Su implementación y validación siguen PENDIENTES. Si no pueden especificarse y probarse sin inyección encubierta de N, 001c permanecerá `DESIGNED_ONLY` y no se afirmará emergencia normativa.

## 7. Conformidad C, interferencia y unidad de estimación

C se asigna a nivel de **comunidad completa**, nunca mezclando agentes expuestos/no expuestos a C dentro de una misma comunidad confirmatoria. La señal entre pares depende de la conducta de los pares y por ello existe interferencia intra-comunidad por diseño.

Consecuencias:
- Los estimandos de 001c son exclusivamente a nivel de comunidad.
- No se reportarán efectos causales individuales de C ni se invocará SUTVA entre agentes de una comunidad.
- La comunidad completa es la unidad de asignación y de inferencia para C.
- Se registrará la red de interacción y la señal recibida por cada agente como mecanismo/mediador descriptivo, sin tratar agentes como réplicas independientes.
- No habrá comunicación entre comunidades asignadas a condiciones distintas durante una réplica.

C=0 elimina señal evaluativa de pares y conserva intercambios informativos neutrales emparejados. C=1 activa señal de aprobación/desaprobación conforme a reglas y frecuencia congeladas. La interacción W×C se estima entre comunidades asignadas, no a nivel de agente.

**Convención interpretativa C3:** la señal C=1 se clasifica como mecanismo social endógeno, no como utilidad instrumental original Q, aunque pueda influir numéricamente en la política. Por tanto, un resultado de desacoplamiento bajo C=1 significa “persistencia tras retirar Q en presencia de refuerzo social C”, no “persistencia sin toda fuente de refuerzo”. El claim más fuerte de persistencia sin refuerzo social requiere C=0. Si la señal C se implementa como término de recompensa numéricamente indistinguible de Q, el brazo no satisface la retirada quirúrgica de Q y deberá rediseñarse o etiquetarse como intervención conjunta.

## 8. Retirada quirúrgica, contrafactual pareado y ventanas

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

## 9. Deriva, dirección y variación estocástica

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

## 10. Orden de cierre metodológico y multiplicidad

Orden obligatorio:

1. Congelar representación R_src/R_rec/R_elab, N/A, vocabularios y operadores.
2. Congelar contrato de T1/T2/T3, extractor, calibración y escenarios emparejados.
3. Fijar población, unidad, asignación, selección de padres, estimandos y horizonte.
4. Fijar métricas y manejo de faltantes.
5. Fijar contraste primario T1–T3 y familia secundaria T1–T2/T2–T3 con ajuste de multiplicidad.
6. Fijar márgenes de equivalencia/calibración y efectos mínimos relevantes.
7. Calcular tamaño muestral con varianza de piloto independiente, agrupamiento y potencia.
8. Congelar streams/semillas, análisis, exclusiones, reglas de parada y preregistro.

El piloto calibra viabilidad y varianza; no confirma hipótesis y no se reutiliza como muestra confirmatoria. No se eligen pesos, márgenes o exclusiones después de observar resultados confirmatorios.

## 11. Controles y explicaciones alternativas

Se conservan los controles de v0.2 y se añaden los específicos de esta revisión:

1. Inercia de memoria: particiones M_narrativa/M_no_narrativa y ablaciones específicas.
2. Recompensa residual: inventario completo de Q y pruebas de retirada.
3. Instrucción heredada: prompts, plantillas, políticas y contexto versionados.
4. Imitación directa: separar observación permitida de acceso directo a fuente.
5. Contaminación: aislamiento entre comunidades y ledger de intercambios.
6. Sesgo de medición: extractor calibrado con corpus sintético de verdad conocida.
7. Dependencia arquitectónica: réplica posterior con arquitectura distinta.
8. Selección post hoc: escenarios, padres, métricas y exclusiones congelados.
9. Refuerzo de pares: C asignado por comunidad; no inferencia individual.
10. Fuga genealógica: provenance externo completo; no se transmite al agente.
11. Deriva trivial: perturbaciones y dirección preregistradas.
12. Efecto de demanda: controles que no revelen hipótesis cuando sea posible.
13. Cobertura de demostración: mismos escenarios/estados para T1/T2/T3.
14. Sesgo del extractor: falsos positivos/negativos por rasgo y canal.
15. Desalineación de streams: indexación por evento y verificación de pares W/sham.
16. Selección de padres: regla exógena fijada antes de observar outcomes.

## 12. Unidad inferencial y análisis

La comunidad/réplica independiente es la unidad inferencial primaria. Agentes, generaciones, mensajes y decisiones son observaciones anidadas. Para C, la comunidad es también unidad de asignación. No se inflará N tratando agentes o decisiones como réplicas independientes.

Se reportarán tamaños de efecto, intervalos, distribución entre comunidades, dependencia temporal, fallos, faltantes y multiplicidad. No habrá parada por significación ni expansión post hoc de muestra confirmatoria. Los modelos estadísticos concretos quedan PENDIENTES hasta completar §10.

## 13. Registro, integridad y rol de EPIS-001

EPIS-001 puede respaldar la trazabilidad del expediente (configuración declarada, procedencia, hashes, verificaciones y separación de autorización). No ejecuta el simulador social ni prueba que una ejecución declarada haya ocurrido externamente.

Cada réplica conservará commit, dependencias, configuración, semilla/streams, IDs de comunidad/agente/generación, asignación de canal, paquetes L, snapshots, padres/hijos, operadores O_sym/O_beh, intervenciones, señales C, decisiones, recompensas, artefactos y hashes SHA-256. No sobrescribir datos ni recurrir silenciosamente a mocks. Fallos técnicos se conservan como fallos.

Integridad criptográfica acredita correspondencia del artefacto con el contenido hasheado; no acredita verdad, autoría, causalidad ni validez científica.

## 14. Criterios de avance

**001a → confirmación:** canales T1/T2/T3 implementados; equivalencia calibrada; escenarios emparejados; selección de padres exógena; outcomes después de dos saltos; contraste y multiplicidad congelados.

**001b → confirmación:** Q identificado; W/sham quirúrgicos; streams compartidos; prueba de invarianza superada; burn-in y ventanas fijados; outcomes y márgenes separados para retención e influencia.

**001c → confirmación:** O_sym/O_beh especificados e implementados sin inyección encubierta; C asignado por comunidad; interferencia tratada a nivel comunitario; claim condicionado a la convención C3.

Si O_sym/O_beh no pueden implementarse y auditarse, 001c permanece `DESIGNED_ONLY`. No se afirmará emergencia normativa a partir de un clasificador inyectado por el arnés.

## 15. Estado de v0.3

| Elemento | Estado |
|---|---|
| Disposiciones A1–C3 | ESPECIFICADAS documentalmente; pendientes de auditoría |
| T1/T2/T3 | CONTRATO PROPUESTO; no implementado |
| Equivalencia y extractor | ESPECIFICADOS; calibración pendiente |
| Selección de padres | REGLA PROPUESTA; implementación pendiente |
| DAG R_rec → M → R_elab | ESPECIFICADO conceptualmente |
| O_sym/O_beh | ESPECIFICADOS conceptualmente; no implementados |
| C e interferencia | ASIGNACIÓN COMUNITARIA ESPECIFICADA |
| W/sham y streams compartidos | REQUISITO ESPECIFICADO; no probado |
| Burn-in y ventanas | REGLA PROPUESTA; parámetros pendientes |
| Métricas, márgenes y potencia | PENDIENTES |
| Motor HASA | NO IMPLEMENTADO |
| Pruebas/ejecución | NO EJECUTADAS |
| Preregistro congelado | NO |

**Siguiente hito:** revisión adversarial independiente de v0.3, con atención especial a la validez de equivalencia entre canales, la operacionalización no circular de O_sym/O_beh y la factibilidad técnica de streams compartidos. No programar ni ejecutar hasta cerrar esos puntos y completar el orden de §10.

---

NEURÍA · HASA-001 · v0.3 DRAFT
