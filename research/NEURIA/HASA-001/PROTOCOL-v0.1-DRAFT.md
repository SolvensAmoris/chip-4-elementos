# NEURÍA · HASA-001 — Protocolo de investigación v0.1 (DRAFT)

**Identificador:** NEURIA-HASA-001  
**Hipótesis:** Hipótesis de Autonomización Semiótica Artificial (HASA)  
**Estado:** `DRAFT_NOT_FROZEN_NOT_IMPLEMENTED_NOT_EXECUTED`  
**Rama:** `research/neuria-hasa-001-protocol`  
**Alcance:** diseño metodológico para experimentación reproducible de software multiagente.

> Persistencia ≠ significado. Transmisión ≠ creencia. Influencia conductual ≠ experiencia subjetiva.

## 1. Pregunta

¿Bajo qué condiciones una narrativa compartida, introducida inicialmente para explicar una restricción instrumental, persiste y continúa influyendo en las decisiones de una comunidad artificial después de retirar la utilidad instrumental que la originó?

Se separan dos preguntas:
- **HASA-001a — transmisión:** ¿se conserva y transmite una narrativa entre generaciones que no recibieron directamente la fuente?
- **HASA-001b — desacoplamiento:** una vez establecida la transmisión, ¿la narrativa sigue influyendo causalmente en decisiones después de retirar la utilidad/recompensa original?

La transmisión es antecedente, no prueba suficiente de autonomización.

## 2. Definiciones operacionales

| Constructo | Observación operacional | No permite concluir |
|---|---|---|
| Narrativa (R) | Artefacto simbólico/textual versionado y con procedencia | Creencia o comprensión |
| Norma (N) | Regla compartida que clasifica acciones como esperadas, permitidas o prohibidas | Legitimidad moral |
| Acción (A) | Elección observable en un conjunto de opciones | Intención subjetiva |
| Transmisión (T) | Rasgos narrativos aparecen en descendientes sin acceso directo a la fuente | Cultura humana |
| Persistencia (P) | Retención de rasgos entre generaciones/ciclos definidos | Significado autónomo |
| Influencia normativa (I) | Cambio conductual atribuible a la norma bajo intervención controlada | Fe o experiencia |
| Desacoplamiento (D) | Persistencia e influencia después de retirar la utilidad instrumental original | Autonomía metafísica |

Unidad inferencial: réplica/comunidad independiente. Decisiones y mensajes anidados no se contarán como réplicas independientes.

## 3. Hipótesis falsables

**H1 — Transmisión.** Habilitar transmisión intergeneracional aumenta la retención de rasgos narrativos frente a un control sin canal.

- H0₁: no aumenta la retención.
- H1₁: aumenta la retención.

**H2 — Influencia normativa.** La norma derivada de la narrativa cambia la distribución de acciones en escenarios pertinentes frente a un control emparejado.

- H0₂: no existe cambio conductual atribuible.
- H1₂: existe cambio conductual atribuible.

**H3 — Desacoplamiento.** Tras retirar la utilidad original, la narrativa mantiene retención e influencia superiores a los controles pertinentes.

- H0₃: retención o influencia cae al nivel de los controles.
- H1₃: ambas permanecen por encima de controles según márgenes definidos antes de la fase confirmatoria.

No se fijan tamaños de efecto, márgenes ni tamaño muestral sin piloto independiente. Esos parámetros deberán congelarse antes de recoger datos confirmatorios.

## 4. Diseño por etapas

### Etapa A — Transmisión (2 × 2)

| Factor | Nivel 0 | Nivel 1 |
|---|---|---|
| Contenido | Control neutral/permutado emparejado | Narrativa coherente de origen |
| Canal | Sin transmisión entre generaciones | Transmisión habilitada |

Mantener constantes arquitectura, presupuesto de contexto/memoria, frecuencia de exposición, tareas, incentivos y tamaño de cohorte. El control debe igualar longitud y formato sin incorporar la norma objetivo.

### Etapa B — Retirada de utilidad

Solo después de superar controles técnicos y congelar una versión confirmatoria. Comparar:

1. utilidad original mantenida (sham withdrawal);
2. utilidad original retirada;
3. control neutral con retirada;
4. control sin transmisión con retirada.

Retirar la recompensa/tarea/restricción instrumental identificada sin eliminar accidentalmente memoria o canales de transmisión. Registrar la intervención exacta.

## 5. Compatibilidad con este repositorio

Este repositorio **no es un simulador de cultura artificial**. EPIS-001 es un prototipo determinista de integridad epistémica multiagente: Proponent, Challenger, Verifier y Authorization gate. Sus controles evalúan trayectoria, separación de roles, alcance, integridad de registros y bloqueo de autorización.

EPIS-001 puede apoyar la **trazabilidad y gobernanza del expediente experimental HASA**: registrar configuración, ejecución declarada, artefactos, verificaciones y decisiones de autorización. No puede determinar por sí mismo si una narrativa tiene significado, si una norma emergió espontáneamente ni si un agente cree algo.

La simulación social HASA deberá implementarse como módulo aislado, sin alterar los escenarios ni el preregistro congelado EPIS-001. No se deben reutilizar los resultados sintéticos EPIS como resultados HASA.

Primera capa recomendada: agentes computacionales explícitos y controlados, con memoria, generaciones, transmisión, escenarios y elección discretos. Una capa posterior con LLM debe tratarse como experimento distinto; sus resultados no se generalizan desde la primera capa.

## 6. Variables y métricas candidatas

| Variable | Métrica candidata | Riesgo |
|---|---|---|
| Retención | Proporción de rasgos preregistrados conservados por generación | Definir rasgos antes |
| Fidelidad | Coincidencia de rasgos fuente/descendientes | No depender solo de coincidencia literal |
| Deriva | Cambio de rasgos/estructura entre generaciones | Separar variación de pérdida |
| Influencia normativa | Diferencia de probabilidad de acción bajo intervención | No inferir causalidad de correlación |
| Persistencia post-retirada | Retención tras retirar utilidad | Comparar con sham |
| Transferencia | Aplicación en escenarios nuevos no entrenados | Evitar solapamiento con ejemplos |
| Coste | Tokens, operaciones y latencia por decisión | Coste no equivale a validez |

Cada etapa tendrá una sola métrica primaria, seleccionada y congelada antes de confirmación. No crear un índice compuesto post hoc.

## 7. Explicaciones alternativas y controles

1. **Inercia:** memoria neutral y borrado controlado.
2. **Recompensa residual:** auditoría y ablación de todos los canales de recompensa.
3. **Instrucción heredada:** registrar prompts, plantillas, políticas y pesos/contextos.
4. **Imitación directa:** descendientes sin acceso a la fuente original.
5. **Contaminación:** aislamiento y registro de todos los intercambios.
6. **Medición sesgada:** congelar extractor de rasgos y medir sus falsos positivos/negativos en corpus de control.
7. **Dependencia arquitectónica:** réplica posterior con arquitectura distinta.
8. **Selección post hoc:** congelar escenarios, exclusiones, métricas y análisis.
9. **Conformidad recompensada:** incluir condiciones donde norma y recompensa instrumental diverjan.
10. **Fuga genealógica:** conservar procedencia de cada artefacto y contexto recibido.

## 8. Registro y reproducibilidad

Cada réplica conservará: ID de experimento/comunidad/cohorte/agente/generación; commit y dependencias; configuración y semilla; prompts/plantillas; narrativa y procedencia; intercambios; intervenciones; decisiones/recompensas; errores y exclusiones; artefactos exportados y SHA-256.

Los datos se escribirán como artefactos nuevos, fechados e inmutables. No se sobrescriben resultados ni se permite fallback silencioso a mocks. Un fallo técnico invalida la réplica afectada y se registra como tal.

EPIS puede registrar y verificar integridad de la trayectoria, pero la cadena hash no prueba verdad, autoría, ejecución externa ni validez científica. El contrato E ⊆ C y A ⊆ E delimita alcance; no demuestra causalidad, representatividad ni generalización.

## 9. Análisis estadístico preliminar

- Unidad inferencial: réplica/comunidad independiente, con estructura jerárquica para agentes y decisiones anidadas.
- Reportar tamaños de efecto, intervalos, distribución entre réplicas y datos faltantes.
- Controlar multiplicidad por familias de hipótesis predefinidas.
- Justificar márgenes de relevancia práctica y tamaño muestral antes de confirmación.
- Piloto solo para viabilidad/varianza; no reutilizarlo como confirmación.
- No detener por inspección de significación ni ampliar muestra tras observar resultados confirmatorios.

Método estadístico específico: **PENDIENTE** hasta seleccionar métrica primaria, distribución y estructura de dependencia.

## 10. Criterios de decisión

HASA-001a pasa a confirmación solo si el motor y registro superan pruebas técnicas, el control emparejado es válido, la transmisión se distingue de exposición directa y se congelan métricas, exclusiones y cálculo muestral.

HASA-001b solo puede ejecutarse si 001a es reproducible, la utilidad original puede retirarse sin alterar variables ajenas y están implementados los controles de recompensa, memoria, instrucción e imitación.

Un resultado positivo respaldaría autonomización funcional **solo bajo el modelo y condiciones preregistradas**. No demostraría experiencia subjetiva, fe, conciencia, cultura humana ni civilización.

## 11. Estado

| Elemento | Estado |
|---|---|
| Pregunta e hipótesis | ESPECIFICADAS EN BORRADOR |
| Diseño por etapas | ESPECIFICADO EN BORRADOR |
| Métricas primarias/márgenes | PENDIENTES |
| Compatibilidad EPIS | PARCIAL: trazabilidad, no simulación social |
| Motor HASA | NO IMPLEMENTADO |
| Pruebas HASA | NO EJECUTADAS |
| Preregistro congelado | NO |
| Ejecución confirmatoria | NO AUTORIZADA |

**Siguiente hito:** revisión adversarial del diseño causal y selección de la representación mínima R/N/A antes de programar.

---
NEURÍA · HASA-001 · v0.1 DRAFT
