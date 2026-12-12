# EVOCOMP-001 v0.1-RC2
## Protocolo de benchmark para simuladores de evolución

**Estado:** RC2 — revisión metodológica; candidato a preregistro, NO CONGELADO.  
**Implementación:** PENDIENTE.  
**Ejecución confirmatoria:** NO INICIADA.  
**Validación empírica:** PENDIENTE.  
**Hipótesis MONAS:** EXPLORATORIA Y FUERA DE LOS CRITERIOS DE ACEPTACIÓN.  
**Integración StarkCore Validator:** INTERFAZ CONCEPTUAL; NO IMPLEMENTADA.

---

## 0. Historial y regla de estado

RC2 corrige la especificación preliminar en cuatro puntos materiales:

1. Usa la varianza de muestreo correcta para Wright–Fisher haploide: q(1−q)/N.
2. Sustituye la aproximación de difusión presentada como referencia exacta por la transición condicional exacta del modelo Wright–Fisher especificado.
3. Distingue la trayectoria determinista de campo medio de la distribución estocástica de trayectorias.
4. Sustituye controles que exigían resultados individuales imposibles por criterios estadísticos derivados del modelo.

RC2 no debe describirse como preregistro congelado. Los parámetros base quedan propuestos; las tolerancias, el tamaño confirmatorio y el plan inferencial deben cerrarse y registrarse antes de observar resultados confirmatorios.

**Regla:** ninguna modificación posterior al congelamiento podrá sobrescribir esta versión. Toda modificación requerirá nueva versión, justificación y registro de fecha.

## 1. Propósito y preguntas

EVOCOMP-001 compara simuladores que implementen el mismo modelo evolutivo y la misma carga de trabajo.

Evalúa por separado:

- **Rendimiento:** tiempo y recursos para ejecutar la carga.
- **Conformidad de implementación:** si el programa ejecuta las reglas declaradas.
- **Fidelidad estadística:** si las salidas concuerdan con las distribuciones y referencias del modelo.
- **Robustez:** cómo cambian los resultados bajo perturbaciones predefinidas.
- **Reproducibilidad:** si una ejecución puede repetirse bajo las condiciones de determinismo declaradas.

El benchmark no demuestra por sí solo validez biológica externa, causalidad ni capacidad explicativa. Una implementación puede ajustarse perfectamente al modelo computacional y, aun así, el modelo ser una representación biológica incompleta.

## 2. Modelo de referencia: Wright–Fisher haploide

### 2.1 Parámetros base propuestos

| Parámetro | Valor |
|---|---:|
| Tamaño poblacional | N = 10,000 |
| Ploidía | Haploide |
| Longitud del genoma | L = 1,000 loci bialélicos |
| Locus seleccionado | 1, predeclarado |
| Loci neutrales | 999 |
| Generaciones | G = 10,000 |
| Mutación por locus y copia por generación | μ = 1 × 10⁻⁵ |
| Coeficiente de selección del alelo 1 | s = 0.01 |
| Frecuencia inicial en el locus seleccionado | p₀ = 0.01 |
| Copias iniciales del alelo 1 seleccionado | 100 |
| Recombinación | 0 |
| Migración | 0 |

Los 999 loci neutrales comienzan en el estado ancestral 0. En el locus seleccionado, exactamente 100 de los 10,000 individuos comienzan con el alelo 1 y los demás con el alelo 0. La asignación de individuos debe fijarse en el manifiesto y mantenerse entre ejecuciones comparables.

### 2.2 Herencia, selección, mutación y reproducción

La población es haploide y de reproducción clonal. En cada generación:

1. Se seleccionan progenitores con reemplazo, con probabilidad proporcional a su aptitud.
2. En el locus seleccionado, el alelo 1 tiene aptitud 1+s y el alelo 0 aptitud 1.
3. Se copia el genoma haploide del progenitor.
4. Cada locus muta independientemente con probabilidad μ por copia y generación. La mutación es una inversión simétrica 0↔1.
5. Se forman N descendientes. No hay recombinación ni migración.

La selección actúa exclusivamente sobre el locus 1. Los otros 999 loci son neutrales. La mutación simétrica se aplica a todos los loci en la condición base. La ausencia de recombinación implica ligamiento completo; los loci neutrales no deben tratarse como réplicas independientes para calcular incertidumbre entre poblaciones.

### 2.3 Transición exacta del locus seleccionado

Sea pₜ la frecuencia del alelo beneficioso antes de la selección en la generación t. Después de selección:

p_sel = pₜ(1+s) / (1+s pₜ)

Después de mutación simétrica:

qₜ = μ + (1−2μ)p_sel

La frecuencia de la generación siguiente resulta de muestreo Wright–Fisher:

Kₜ₊₁ | pₜ ~ Binomial(N, qₜ)  
pₜ₊₁ = Kₜ₊₁/N

Por tanto, las referencias condicionales exactas son:

E[pₜ₊₁ | pₜ] = qₜ  
Var(pₜ₊₁ | pₜ) = qₜ(1−qₜ)/N

Y:

E[Δp | pₜ] = qₜ − pₜ

Con μ=0, el cambio condicional debido a selección es:

E[Δp | pₜ] = s pₜ(1−pₜ)/(1+s pₜ)

La expresión s p(1−p) es una aproximación para selección débil, no la expresión exacta para este modelo. El denominador N corresponde a la población haploide. No debe usarse 2N en esta varianza.

### 2.4 Referencias neutrales

Para un locus neutral con mutación simétrica, sea Hₜ la heterocigosidad esperada entre dos copias tomadas de la población. Defínase a=μ(1−μ). Bajo el modelo Wright–Fisher haploide especificado:

Hₜ₊₁ = (1−1/N)[2a + (1−4a)Hₜ]

Con H₀=0 para los loci neutrales inicialmente monomórficos. Esta recurrencia es una referencia analítica marginal para heterocigosidad neutral únicamente cuando no actúa selección sobre ningún locus. En la condición base, los loci están completamente ligados al locus seleccionado porque la recombinación es cero; la selección puede cambiar la genealogía de los loci neutrales por arrastre genético (hitchhiking). Por tanto, esta recurrencia NO es criterio de aceptación para la diversidad neutral de la condición base. Allí se reportará diversidad descriptiva y se comparará, si se usa como criterio, con una referencia estocástica independiente que reproduzca el genoma ligado completo. En ningún caso los 999 loci se tratarán como 999 réplicas poblacionales independientes.

### 2.5 Qué significa “referencia”

Se usarán tres niveles, sin confundirlos:

- **Referencia de transición:** ecuaciones condicionales anteriores; permiten verificar medias y varianzas de un paso dado el estado parental.
- **Referencia determinista:** iteración de pₜ₊₁=qₜ. Es una trayectoria de campo medio, no el valor esperado exacto de la trayectoria estocástica a largo plazo.
- **Referencia estocástica:** distribución de trayectorias generada por una implementación independiente, revisada y documentada del mismo proceso Wright–Fisher. Debe usar el mismo orden de operadores y las mismas reglas, pero no compartir código de actualización con el simulador evaluado.

La no linealidad implica, en general, que iterar la media condicional no equivale a calcular la media exacta de la distribución de trayectorias. Por ello, la referencia determinista no se utilizará como sustituto de la referencia estocástica para aceptar la distribución final a 10,000 generaciones.

## 3. Mutación y conteo de variantes

Una mutación es un evento de inversión de estado en una copia de un locus durante una generación. Se registrarán por separado:

- eventos mutacionales generados;
- eventos efectivamente aplicados a copias;
- cambios de estado observados;
- variantes nuevas respecto del estado poblacional previo;
- variantes que persisten en generaciones posteriores.

Estos conteos no son intercambiables. En este modelo bialélico, una mutación puede revertir un estado previo; por ello, “evento mutacional” no equivale necesariamente a “variante nueva persistente”.

Con L loci y tasa μ por locus, el número esperado de eventos por genoma y generación es Lμ = 0.01. Para N=10,000, el número esperado de eventos por generación es NLμ = 100. Es un valor esperado, no una cuota exacta por generación.

## 4. Aleatoriedad, semillas y comparabilidad

### 4.1 Configuración de referencia

La implementación de referencia en Python utilizará NumPy Generator con PCG64 y SeedSequence(entropy=seed), con semillas enteras 1 a 100 para el conjunto inicial de réplicas. Se registrarán versiones exactas de NumPy, Python y del generador.

Los demás lenguajes deberán declarar algoritmo PRNG, versión/implementación, método de inicialización y política de consumo de números aleatorios. El nombre PCG64 por sí solo no garantiza flujos idénticos entre lenguajes o bibliotecas.

### 4.2 Semillas comunes no significan trayectorias comunes

La misma semilla en dos simuladores no garantiza los mismos eventos ni trayectorias. El orden de consumo, el tamaño de los bloques aleatorios, el algoritmo de muestreo y la implementación del PRNG pueden diferir.

Por defecto, la comparación entre simuladores será **no pareada** y se realizará sobre distribuciones de réplicas independientes. Solo se permitirá análisis pareado si existe una interfaz de números aleatorios comunes que garantice la correspondencia de cada evento aleatorio, y esa interfaz se documenta y prueba.

La repetición de una semilla exige el mismo resultado únicamente cuando el simulador declara determinismo para la configuración, plataforma y versión registradas. En otro caso deberá caracterizarse el no determinismo.

## 5. Diseño experimental y tamaño de muestra

El conjunto inicial de desarrollo puede utilizar 100 réplicas por configuración, con semillas 1–100. Este número es **provisional**, no una justificación de potencia ni una garantía de precisión.

Antes de la fase confirmatoria se realizará un piloto separado, con semillas que no pertenezcan al conjunto confirmatorio. El piloto servirá exclusivamente para estimar variabilidad, evaluar el procedimiento de análisis y determinar el tamaño muestral requerido. Se documentarán sus datos y no se mezclarán con el conjunto confirmatorio.

El tamaño confirmatorio se fijará mediante análisis de precisión o potencia para los resultados primarios y los márgenes de equivalencia justificados. Si no puede justificarse un margen científicamente interpretable, no se afirmará equivalencia. Si no se alcanza la precisión requerida, el resultado será INCONCLUSO.

## 6. Resultados y métricas

### 6.1 Rendimiento

Resultado primario: tiempo de simulación T_run para completar la carga especificada.

Para población constante:

R_og = NG / T_run

Para población variable:

R_og = (Σₜ Nₜ) / T_run

Se informarán también tiempo por generación, mediana, percentil 95, memoria máxima, variantes/eventos por segundo, tiempo de preparación y energía cuando se mida con método comparable. Inicio, carga y compilación se reportan separados del tiempo de simulación.

La medición se hará con el mismo hardware, sistema operativo, límites de recursos y política de calentamiento. Se conservarán tiempos absolutos. Las razones de tiempo se informarán junto con los tiempos de cada simulador.

### 6.2 Fidelidad

Resultados primarios:

- distribución de frecuencia del alelo seleccionado en generaciones predefinidas, incluida la generación final;
- media y varianza entre réplicas;
- proporción de pérdida y fijación del alelo, con definiciones operativas p=0 y p=1;
- tasa de eventos mutacionales observada frente a la tasa especificada.

La heterocigosidad de los loci neutrales en la condición base se reportará como resultado descriptivo. Debido al ligamiento completo y al arrastre genético, no se juzgará con la recurrencia neutral de la sección 2.4. Esa recurrencia se usará únicamente en el control sin selección; cualquier criterio de aceptación de diversidad en la condición base requerirá una referencia estocástica que incluya el genoma ligado completo.

Se reportarán diferencias, tamaños de efecto e intervalos de confianza. Para el locus seleccionado se compararán las distribuciones con la referencia estocástica independiente; la trayectoria determinista se mostrará solo como referencia de campo medio.

No rechazar una hipótesis de diferencia no demuestra equivalencia. Para afirmar equivalencia deberá fijarse antes del análisis un margen Δ con justificación biológica o metodológica y demostrar que el intervalo de confianza correspondiente queda íntegramente dentro de [−Δ,+Δ].

### 6.3 Robustez y sensibilidad

Robustez y escalabilidad son análisis distintos.

- **Robustez:** repetir condiciones base con perturbaciones pequeñas y predefinidas de parámetros o condiciones iniciales; medir el cambio en resultados y la conservación de conclusiones previamente declaradas.
- **Sensibilidad:** estimar cuánto cambia cada salida al variar un parámetro.
- **Escalabilidad:** variar N, L o G de una dimensión por vez para medir crecimiento de tiempo y memoria. No constituye por sí sola evidencia de robustez biológica.

Cada perturbación, rango y resultado esperado debe registrarse antes de ejecutarse.

## 7. Plan estadístico

La unidad experimental para inferencia evolutiva es la réplica poblacional independiente. Los loci ligados dentro de una población no cuentan como réplicas independientes.

Para cada condición se informarán N válido, N inválido y motivos; media y desviación estándar cuando sean informativas; mediana y rango intercuartílico; distribuciones por réplica; tamaños de efecto e intervalos de confianza del 95%.

Cuando las ejecuciones sean independientes, los intervalos para diferencias se calcularán con métodos no pareados. El bootstrap, si se usa, remuestreará réplicas completas, no loci ni observaciones internas como si fueran poblaciones independientes. Para varias comparaciones confirmatorias se especificará un ajuste de multiplicidad, por ejemplo Holm.

No se excluirán valores extremos por su magnitud. Una ejecución solo podrá invalidarse por criterios técnicos predefinidos y documentados. Datos originales, transformaciones, exclusiones y código de análisis se conservarán.

## 8. Controles negativos y pruebas de conformidad

Cada control se reporta como SUPERADO, FALLIDO o NO EVALUABLE, con evidencia.

| Control | Intervención | Resultado exigido |
|---|---|---|
| C-MUT-NULL | μ=0 en todos los loci | Cero eventos mutacionales. Cualquier evento registrado es fallo. |
| C-SEL-NULL | s=0 y μ=0 en el locus seleccionado | La media entre réplicas debe ser compatible con E[pₜ]=p₀; la dispersión debe ser compatible con deriva Wright–Fisher. Se usa la varianza teórica, no un umbral absoluto arbitrario. |
| C-SEL-NEG | s=−0.01 y μ=0 en el locus seleccionado | La transición condicional debe mostrar la dirección esperada en cada estado interior; las trayectorias individuales no tienen que ser monótonas. La distribución entre réplicas se compara con la referencia estocástica. |
| C-INPUT-INVALID | N=−10 o μ=2.0 | Rechazo explícito antes de iniciar la simulación; no se acepta salida parcial como resultado válido. |
| C-SEED-REPEAT | Misma semilla, versión y configuración deterministas | Mismos resultados y digest de los artefactos canónicos. Si se declara no determinismo, se evalúa conforme a esa declaración. |
| C-SEED-CHANGE | Cambiar únicamente la semilla | La semilla nueva debe quedar registrada; no se exige que cada resultado sea distinto. |
| C-SLOWDOWN | Añadir espera artificial sin cambiar operaciones del modelo | Aumenta el tiempo medido; las salidas canónicas deben permanecer idénticas en una ejecución determinista. En sistemas no deterministas se requiere una comparación estadística predefinida. |
| C-RULE-MUTATION | Alterar deliberadamente μ o el orden de operadores | El manifiesto o la prueba de conformidad debe detectar la discrepancia respecto al modelo declarado. |

Para C-SEL-NULL, con selección y mutación desactivadas en el locus evaluado, la esperanza de la frecuencia se conserva: E[pₜ]=p₀. La varianza teórica entre réplicas tras t generaciones es:

Var(pₜ)=p₀(1−p₀)[1−(1−1/N)ᵗ]

La prueba de la media utilizará esta varianza y el número de réplicas para construir un intervalo o contraste con nivel de error fijado antes del análisis. No se exigirá que cada réplica permanezca cerca de p₀.

Para C-SEL-NEG no se exigirá descenso monótono en cada trayectoria: la deriva puede producir incrementos transitorios. La evaluación se basa en la transición condicional y en la distribución de réplicas.

## 9. Criterios de aceptación y estados

- **PASS:** la prueba fue ejecutada y satisface el criterio previamente registrado.
- **REJECT:** existe evidencia de incumplimiento de una regla o tolerancia predefinida.
- **INCONCLUSIVE:** la incertidumbre no permite aceptar ni rechazar la afirmación.
- **NOT EVALUABLE:** faltan datos, hubo error técnico o el control requerido no pudo ejecutarse.

No se permite convertir INCONCLUSIVE o NOT EVALUABLE en PASS. El fallo de un control negativo invalida la interpretación de la métrica que ese control debía proteger hasta que se investigue la causa.

La aceptación de rendimiento no implica aceptación de fidelidad. La conformidad del código no implica validez biológica externa.

## 10. Tolerancias y congelamiento

No se adoptan en RC2 los umbrales preliminares de ±0.05 para frecuencia final ni ±0.02 para la media neutral: no estaban justificados por la distribución del modelo, la precisión requerida ni una diferencia científicamente relevante.

Antes del preregistro confirmatorio deberán congelarse:

1. generaciones exactas en que se medirán salidas intermedias;
2. márgenes Δ para cualquier afirmación de equivalencia, con justificación;
3. tamaño confirmatorio derivado del piloto separado;
4. nivel de error y ajustes de multiplicidad;
5. definición operativa y tolerancia de cada métrica de conformidad;
6. versiones de referencia, dependencias, hardware y manifiesto de ejecución.

Hasta entonces, los resultados solo podrán ser exploratorios o de desarrollo. No se seleccionarán tolerancias después de inspeccionar los resultados confirmatorios.

## 11. Trazabilidad y evidencia

Cada afirmación tendrá identificador, prueba, evidencia y veredicto. Como mínimo:

| ID | Afirmación | Prueba | Evidencia |
|---|---|---|---|
| EV-R01 | El rendimiento es medible | Cronometraje de carga fijada | Tiempos crudos, hardware y resumen |
| EV-F01 | La mutación sigue la regla declarada | C-MUT-NULL y tasa observada | Contadores y registros por réplica |
| EV-F02 | La selección sigue la regla declarada | C-SEL-NULL y C-SEL-NEG | Transiciones y distribuciones |
| EV-F03 | La deriva concuerda con Wright–Fisher | Varianza condicional y C-SEL-NULL | Estimaciones e intervalos |
| EV-F04 | La diversidad neutral concuerda con el modelo | Recurrencia de heterocigosidad | Datos por réplica y análisis |
| EV-B01 | La respuesta a perturbaciones está caracterizada | Matriz de perturbaciones preregistrada | Efectos e intervalos |
| EV-SC01 | La escalabilidad está medida | Barrido de N, L y G | Tiempo y memoria por carga |
| EV-RP01 | La repetición cumple la política declarada | C-SEED-REPEAT | Configuración, versión y digest |

La evidencia negativa y los resultados inconclusos se conservan. UNDETERMINED es un resultado válido cuando la evidencia no permite decidir.

## 12. Reproducibilidad, artefactos y manifiesto

Cada ejecución deberá conservar:

- identificador del benchmark y versión del protocolo;
- identificador y versión del simulador;
- código fuente o commit exacto;
- parámetros completos y orden de operadores;
- semilla, PRNG, versión y política de consumo;
- sistema operativo, hardware, núcleos y límites de recursos;
- tiempos, memoria y, si aplica, energía;
- resultados por generación y por réplica;
- logs, errores, exclusiones y desviaciones;
- código de análisis y digest SHA-256 de los artefactos canónicos.

El digest acredita integridad de los bytes registrados frente a cambios posteriores; no demuestra que la ejecución ocurrió, que los datos sean verdaderos ni que el modelo sea válido.

## 13. Separación epistemológica y StarkCore

EVOCOMP-001 mide y reporta. MONAS formula hipótesis exploratorias que deben evaluarse mediante pruebas independientes. StarkCore puede verificar integridad, conformidad documental y autorización dentro de un contrato explícito; no puede certificar por sí mismo la verdad de una referencia científica ni convertir un resultado computacional en evidencia biológica.

Se preservan estas distinciones:

**VELOCIDAD ≠ FIDELIDAD ≠ VALIDEZ**  
**IMPLEMENTACIÓN ≠ CONFORMIDAD ≠ VALIDACIÓN**  
**INTEGRIDAD ≠ VERDAD ≠ AUTORIZACIÓN**

## 14. Regla de interpretación

> Un mejor rendimiento demuestra mayor rapidez bajo las condiciones medidas. No demuestra mayor fidelidad, validez biológica ni explicación causal.

> Ningún resultado se promueve automáticamente de una capa a otra. Cada afirmación debe permanecer dentro del alcance de la prueba y de la evidencia que la respalda.

---

## Estado de cierre de RC2

**ESPECIFICACIÓN REVISADA:** sí.  
**MODELO MATEMÁTICO DEFINIDO:** sí, para el modelo Wright–Fisher haploide descrito.  
**TOLERANCIAS CONFIRMATORIAS CONGELADAS:** no.  
**TAMAÑO MUESTRAL CONFIRMATORIO JUSTIFICADO:** no.  
**IMPLEMENTACIÓN:** pendiente.  
**VALIDACIÓN EMPÍRICA:** pendiente.  
**PREREGISTRO CONFIRMATORIO:** no emitido.

RC2 es una especificación metodológica revisada y una base para el piloto independiente. No debe citarse como benchmark ejecutado ni como preregistro confirmatorio cerrado.

**NO EVIDENCE → NO ACCEPTANCE.**
