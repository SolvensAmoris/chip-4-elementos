# NEURÍA · HASA-001 — Protocolo v0.2 (DRAFT, revisión adversarial incorporada)

**Identificador:** NEURIA-HASA-001  
**Estado:** `DRAFT_NOT_FROZEN_NOT_IMPLEMENTED_NOT_EXECUTED`  
**Rama:** `research/neuria-hasa-001-protocol`  
**Predecesor:** `PROTOCOL-v0.1-DRAFT.md`  
**Relación:** esta versión amplía y no reemplaza el borrador v0.1. No modifica EPIS-001.

> Persistencia ≠ significado. Transmisión ≠ creencia. Influencia conductual ≠ experiencia subjetiva.

## 0. Cambios respecto de v0.1

Se incorporan: DAG causal y estimandos explícitos; separación entre contenido narrativo y norma mediante ablación; definición operacional de los canales de transmisión; intervención quirúrgica sobre utilidad; tratamiento de conformidad social como mecanismo experimental separado; orden obligatorio representación → estimando → métrica → margen → tamaño muestral; ventana pre/post y DiD candidata; métrica de deriva narrativa bajo perturbación.

Ninguna métrica confirmatoria ni tamaño muestral queda congelado en esta versión. La versión sigue siendo un diseño, no un preregistro ejecutable.

## 1. Pregunta y alcance

¿Bajo qué condiciones una narrativa compartida, introducida inicialmente para explicar una restricción instrumental, persiste y continúa influyendo en decisiones comunitarias después de retirar la utilidad instrumental que la originó?

Se separan:
- **HASA-001a — transmisión:** retención y transmisión entre generaciones sin exposición directa a la fuente.
- **HASA-001b — desacoplamiento:** persistencia e influencia conductual después de retirar la utilidad original.
- **HASA-001c — mecanismo social:** contribución de la conformidad/refuerzo entre pares a la persistencia e institucionalización normativa.

La transmisión es necesaria para estudiar herencia cultural en este diseño, pero no basta para establecer autonomización. La conformidad no se presume confound ni se elimina por defecto: se manipula como mecanismo potencial.

## 2. Representación mínima preregistrable (R/N/A)

Antes de elegir métricas se fija una representación estructurada y legible por máquina. No se empleará similitud textual libre ni embeddings como métrica primaria inicial.

### 2.1 Narrativa R

Una narrativa se representa como una tupla versionada:

`R = (origin, actor, event, cause, consequence, prescription, scope, provenance)`

- `origin`: identificador de la condición o evento de origen.
- `actor`: entidad o rol al que se refiere el relato.
- `event`: evento descrito.
- `cause`: relación causal afirmada.
- `consequence`: resultado atribuido.
- `prescription`: regla o recomendación derivada, si existe.
- `scope`: situaciones a las que se aplica.
- `provenance`: linaje de exposición/transmisión; metadato, no rasgo semántico.

Los campos semánticos se codifican mediante vocabularios finitos y versionados en el piloto. `provenance` se excluye de la distancia semántica para evitar que el linaje determine artificialmente la similitud.

### 2.2 Norma N

`N = (condition, action, deontic_status, scope, priority)`

- `condition`: estado del entorno que activa la norma.
- `action`: acción evaluada.
- `deontic_status`: EXPECTED, PERMITTED o PROHIBITED.
- `scope`: conjunto de situaciones aplicables.
- `priority`: regla de desempate, si existe.

La norma se implementa como clasificador explícito separado del texto narrativo y separado de la función de recompensa.

### 2.3 Acción A

Acción elegida de un conjunto discreto preregistrado para cada escenario. Se registran opciones disponibles, acción elegida, puntuación/recompensa y si la acción coincide con N. No se infiere intención.

### 2.4 Restricción de alcance

Esta representación permite medir transmisión de contenido estructurado y efectos de reglas explícitas. No captura toda la riqueza semántica de lenguaje natural. Una capa LLM posterior será un estudio distinto, con representación y validación propias.

## 3. DAG causal y variables

DAG conceptual por generación (t):

`U_t → R_t → N_t → A_t → L_t → R_(t+1)`

Aristas adicionales que deben medirse:
- `M_t → R_t, N_t, A_t`: memoria disponible.
- `Q_t → A_t`: recompensa/objetivo instrumental.
- `C_t → N_t, A_t`: presión de conformidad/refuerzo social.
- `E_t → A_t`: escenario y opciones.
- `T_t → L_t`: mecanismo/canal de transmisión habilitado.
- `W_t → Q_t`: intervención de retirada de utilidad.
- `B_t → C_t`: intervención sobre refuerzo entre pares.

Donde:
- `U`: condición instrumental inicial.
- `R`: artefacto narrativo.
- `N`: clasificador normativo.
- `A`: acción.
- `L`: traza/paquete transmisible.
- `M`: memoria no narrativa y memoria narrativa disponible.
- `Q`: recompensa instrumental.
- `C`: conformidad social.
- `E`: escenario.
- `T`: asignación del canal.
- `W`: retirada/sham.
- `B`: intervención de conformidad.

El DAG es una hipótesis causal del diseño, no un hallazgo. Las variables manipuladas, medidas y bloqueadas se registrarán por separado. No se ajustará automáticamente por mediadores posteriores al tratamiento.

## 4. Canal de transmisión L: definición exacta

El factor `T` no significa “transmisión” en abstracto. La unidad transmisible será el paquete `L`, con esquema y serialización versionados.

**Canal primario v0.2: paquete estructurado R**, que contiene exclusivamente los campos semánticos de R y su versión. No transmite pesos, gradientes, prompts ocultos, recompensa, memoria privada ni demostraciones conductuales.

Condiciones:
- **T=1:** el paquete R de un agente padre se entrega al agente hijo mediante el canal experimental documentado.
- **T=0:** el agente hijo no recibe paquete R ni acceso indirecto a la fuente; recibe un paquete neutral emparejado en longitud/formato.
- Toda entrega registra hash, versión, emisor, receptor, generación y momento.
- Resumen, copia literal de texto libre y demostración conductual quedan fuera de este primer canal. Se estudiarán como canales distintos, no se mezclarán.

La asignación de canal y la exposición efectiva se registran por separado para distinguir intención de tratamiento de cumplimiento.

## 5. Estimandos e hipótesis

### H1 — Efecto de habilitar transmisión

Estimando primario de 001a: efecto por intención de tratar de asignar T=1 frente a T=0 sobre retención de rasgos semánticos R en la generación descendiente predefinida, promediado sobre el factor de contenido y reportando interacción `T × contenido`.

La interacción es esencial: evita atribuir al canal una retención que también aparece con paquetes neutrales. La definición exacta de retención se fija después de cerrar el vocabulario y antes del piloto.

- H0₁: efecto ITT de T sobre retención = 0 dentro del margen nulo preregistrado.
- H1₁: efecto ITT de T sobre retención supera el margen mínimo relevante.

### H2 — Efecto causal de N, distinto de R

Diseño de ablación factorial, manteniendo R disponible:

1. R presente + N activo.
2. R presente + N ablacionado (clasificador deshabilitado).
3. R neutral + N neutral/control.
4. R presente + N activo, pero norma no aplicable al escenario (control de especificidad).

Estimando: diferencia en la probabilidad de acción conforme a N entre N activo y N ablacionado, condicionada a escenarios donde N aplica y manteniendo idénticos R, M, Q, E y opciones. La comparación identifica el efecto del mecanismo normativo implementado, no una “comprensión” del relato.

- H0₂: efecto de ablación de N = 0.
- H1₂: ablacionar N reduce la influencia normativa observada.

Si el efecto persiste tras ablacionar N, no se atribuirá a la norma: puede proceder del contenido R, de memoria u otra ruta.

### H3 — Desacoplamiento tras retirada de utilidad

Estimando primario candidato: efecto de asignación a retirada de utilidad frente a sham sobre el cambio pre/post de retención R, por comunidad independiente.

`DiD = (Y_post − Y_pre)_withdrawal − (Y_post − Y_pre)_sham`

`Y` es la retención de rasgos R definida con la representación de §2. La ventana pre y post tendrá igual número de oportunidades de transmisión/decisión y se fijará antes de confirmación. Se reportará además influencia normativa en escenarios pertinentes; no se combinarán ambos resultados en un índice.

La DiD estima el efecto relativo de retirada, no demuestra por sí sola autonomía. Para apoyar desacoplamiento, la retención post-retirada y la influencia normativa deben superar controles y márgenes previamente fijados. Si el diseño no satisface supuestos de comparabilidad temporal, se reemplazará antes de confirmar por un estimando experimental directo entre brazos, documentando la razón.

- H0₃: no hay persistencia/influencia post-retirada por encima de controles y márgenes.
- H1₃: retención e influencia permanecen por encima de controles y márgenes.

## 6. Memoria, recompensa y norma: ablaciones quirúrgicas

En la primera capa de agentes computacionales explícitos:

- **Q/recompensa:** término numérico del objetivo instrumental usado para seleccionar o evaluar acciones.
- **M/memoria:** estado persistente legible por la política, con particiones separadas para memoria narrativa R y memoria no narrativa.
- **N/norma:** clasificador explícito que etiqueta acción/estado como EXPECTED, PERMITTED o PROHIBITED.

No se permitirá que la misma variable o función de código implemente simultáneamente Q y N. La recompensa no podrá leer directamente el campo `deontic_status`; el clasificador N no podrá modificar Q.

### Retirada W

- **W=1:** se fija a cero o se elimina únicamente el término de utilidad instrumental identificado en el objetivo Q.
- **W=0 sham:** se ejecuta el mismo procedimiento de intervención y registro, pero se conserva el valor funcional de Q.
- M, R, N, opciones de acción, presupuesto, canal y escenarios permanecen invariantes salvo que sean el objeto explícito de otro factor.

### Prueba de invarianza

Antes de interpretar W:
1. Exportar snapshots de M, R, N, configuración de canal y escenarios inmediatamente antes de intervenir.
2. Aplicar W o sham.
3. Comparar byte a byte todos los artefactos que por diseño no deben cambiar.
4. Verificar que solo cambió Q y el metadato de intervención correspondiente.
5. Registrar hashes y resultado de la prueba.

Para brazos sin canal, el paquete exógeno programado para entrega debe ser idéntico entre W y sham aunque no se entregue al agente. Para brazos con canal, la secuencia de paquetes entregados debe ser idéntica por diseño entre W y sham. Cualquier divergencia no prevista invalida la comparación afectada y se informa; no se corrige silenciosamente.

## 7. Conformidad social: mecanismo, no confound por defecto

La presión de conformidad puede ser parte constitutiva de la institucionalización. No se eliminará del diseño completo ni se ajustará como covariable post hoc.

Se manipula como factor experimental independiente:
- **C=0:** sin señal de aprobación/desaprobación de pares; se mantienen iguales los intercambios informativos no evaluativos.
- **C=1:** señal de aprobación/desaprobación de pares según conducta normativa, con reglas y frecuencia predefinidas.

Se reportan por separado:
- **HASA-A:** transmisión/persistencia sin refuerzo normativo de pares (C=0).
- **HASA-B:** transmisión/persistencia con refuerzo normativo de pares (C=1).

La interacción `W × C` estima si el efecto de retirar utilidad depende de la conformidad. Si C=1 sostiene la norma, eso es evidencia de un mecanismo social funcional en este modelo, no evidencia de legitimidad, fe ni experiencia. Se registrará si las señales de pares son informativas, recompensantes o ambas; no se cambiarán durante la ejecución.

## 8. Deriva narrativa y perturbación

Retención sin perturbación puede ser trivial en un sistema determinista. Se añade una prueba de deriva bajo mutación controlada.

Con la tupla R de §2, definir distancia ponderada de rasgos:

`d(R_i,R_j) = Σ_k w_k · 1[R_i,k ≠ R_j,k] / Σ_k w_k`

Los pesos `w_k`, tratamiento de campos ausentes y equivalencias de vocabulario se fijarán con datos sintéticos de calibración antes de confirmar. Provenance se excluye. Se reportan por separado:
- retención de rasgos nucleares;
- deriva total;
- pérdida de campos;
- aparición de rasgos nuevos;
- preservación de la prescripción normativa.

Perturbaciones predefinidas podrán incluir sustitución controlada de un campo no nuclear, cambio de escenario o reemplazo parcial de agentes. La magnitud y frecuencia se fijan antes de ejecutar. No se denominará “resiliencia” a la mera copia exacta sin perturbación.

## 9. Orden obligatorio de cierre metodológico

No seleccionar test estadístico, margen o tamaño muestral antes de completar esta secuencia:

1. **Representación:** congelar esquema R/N/A, vocabularios y versión.
2. **Estimando:** fijar población, unidad, contraste, horizonte y tratamiento.
3. **Métrica:** especificar fórmula, datos requeridos y manejo de faltantes.
4. **Margen:** justificar efecto mínimo de relevancia práctica y región nula.
5. **Tamaño muestral:** calcular con varianza de piloto independiente, potencia y estructura de agrupamiento.
6. **Preregistro:** congelar análisis, exclusiones, semillas/plan de semillas y reglas de parada antes de confirmación.

El piloto calibra viabilidad y varianza; no confirma hipótesis y no se reutiliza como muestra confirmatoria.

## 10. Controles y explicaciones alternativas

1. Inercia de memoria: partición narrativa/no narrativa, controles neutrales y ablación específica.
2. Recompensa residual: inspección de todos los términos de Q y pruebas de ablación.
3. Instrucción heredada: registrar prompts, plantillas, políticas y contexto entregado.
4. Imitación directa: descendientes sin acceso directo a la fuente.
5. Contaminación: aislamiento de cohortes y registro de cada intercambio.
6. Sesgo de medición: calibrar extractor de rasgos con corpus sintético de verdad conocida.
7. Dependencia arquitectónica: réplica posterior con arquitectura distinta.
8. Selección post hoc: congelar escenarios, métricas y exclusiones.
9. Refuerzo de pares: manipular C como factor, no eliminarlo universalmente.
10. Fuga genealógica: procedencia completa de cada artefacto.
11. Deriva determinista trivial: perturbaciones con magnitud y frecuencia preregistradas.
12. Efecto de demanda experimental: escenarios de control que no revelen la hipótesis al agente cuando el diseño lo permita.

## 11. Unidad inferencial y análisis

La unidad inferencial primaria es la comunidad/réplica independiente. Agentes, generaciones, mensajes y decisiones son observaciones anidadas, no réplicas independientes.

El análisis deberá:
- estimar efectos por comunidad y su distribución entre réplicas;
- modelar dependencia intra-comunidad y temporal;
- reportar tamaños de efecto e intervalos;
- controlar multiplicidad por familias de hipótesis;
- declarar faltantes, exclusiones y fallos técnicos;
- no detenerse por inspección de significación;
- no ampliar muestra confirmatoria después de observar resultados.

El modelo estadístico concreto queda PENDIENTE hasta cerrar §2 y §5–§9. No se prescribe automáticamente TOST ni DiD si sus supuestos no corresponden al diseño final.

## 12. Registro, integridad y rol de EPIS-001

EPIS-001 podrá respaldar la trazabilidad del expediente: configuración declarada, procedencia, hashes, verificaciones y separación de autorización. No ejecuta el simulador social ni prueba que una ejecución declarada haya ocurrido externamente.

Cada réplica conservará commit, dependencias, configuración, semilla, IDs de comunidad/agente/generación, paquetes L, snapshots pre/post, intervenciones, decisiones, recompensas, artefactos y hashes SHA-256. No sobrescribir datos; no fallback silencioso a mocks. Una réplica técnicamente inválida se conserva como fallo, no se elimina del registro.

Integridad criptográfica acredita que un artefacto coincide con el contenido hasheado; no acredita verdad, autoría, causalidad ni validez científica.

## 13. Criterios de avance

**001a → confirmación:** canal L implementado según contrato; transmisión directa distinguible; esquema R congelado; extractor calibrado; control neutral emparejado; unidad y estimando definidos.

**001b → confirmación:** utilidad Q identificada; W/sham quirúrgicos; prueba de invarianza superada; ventanas pre/post definidas; métrica y margen congelados; controles de memoria/recompensa/instrucción.

**001c → confirmación:** C manipulado independientemente de Q y N; señal de pares especificada; interacción W×C preregistrada.

Un resultado positivo solo respaldará autonomización funcional bajo el modelo, arquitectura y condiciones estudiadas. No demuestra experiencia subjetiva, fe, conciencia, comprensión fenomenológica, cultura humana ni civilización.

## 14. Estado de v0.2

| Elemento | Estado |
|---|---|
| DAG conceptual | ESPECIFICADO; identificación pendiente |
| Representación R/N/A | PROPUESTA; vocabularios pendientes |
| Canal L | CONTRATO PROPUESTO |
| Estimandos H1–H3 | FORMULADOS; métrica primaria pendiente |
| Ablación R/N | DISEÑADA; no implementada |
| Retirada Q y sham | DISEÑADA; prueba de invarianza pendiente |
| Conformidad C | Factor experimental propuesto |
| Distancia de deriva | Fórmula candidata; pesos pendientes |
| Margen y tamaño muestral | PENDIENTES |
| Motor HASA | NO IMPLEMENTADO |
| Pruebas/ejecución | NO EJECUTADAS |
| Preregistro congelado | NO |

**Siguiente hito:** revisión adversarial de v0.2; después, cerrar vocabularios y especificación de datos. No programar ni ejecutar hasta completar el cierre metodológico.

---
NEURÍA · HASA-001 · v0.2 DRAFT
