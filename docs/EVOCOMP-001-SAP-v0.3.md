# EVOCOMP-001 | Statistical Analysis Plan (SAP) v0.3

**Estado:** borrador metodológico; pendiente de preregistro.  
**Fase ejecutable inicial:** verificación analítica y transición condicional del locus seleccionado.  
**No demostrado:** distribución final a G=10,000, fidelidad del genoma ligado completo, validez biológica y equivalencia entre simuladores.

## 0. Regla de interpretación

Rendimiento, conformidad de implementación, fidelidad estadística y validez biológica son afirmaciones distintas. Ninguna se infiere automáticamente de otra. `UNDETERMINED` es un resultado válido.

Este documento corrige y amplía RC2. En caso de discrepancia, los parámetros y reglas del modelo de RC2 son la base normativa, salvo modificación explícita, versionada y justificada.

## 1. D3. Modelo y parámetros base

Población haploide Wright–Fisher de tamaño constante:

| Parámetro | Valor |
|---|---:|
| N | 10,000 |
| L | 1,000 loci bialélicos |
| Locus seleccionado | 1 |
| Loci neutrales | 999 |
| G | 10,000 |
| Mutación simétrica por copia, locus y generación | μ = 10⁻⁵ |
| Ventaja del alelo 1 en el locus seleccionado | s = 0.01 |
| Frecuencia inicial del alelo 1 seleccionado | p₀ = 0.01 (100 copias) |
| Recombinación / migración | 0 / 0 |

Los loci neutrales comienzan en estado ancestral 0, conforme a RC2. No comienzan en equilibrio mutación-deriva. La asignación inicial de las 100 copias del alelo 1 debe ser determinista y quedar registrada en el manifiesto.

La selección actúa exclusivamente en el locus seleccionado. Los 999 loci restantes son neutrales y completamente ligados por ausencia de recombinación. No son réplicas poblacionales independientes.

Los parámetros describen un escenario computacional controlado. No identifican ni validan una población biológica concreta.

## 2. D4. Mecanismo exacto de transición

En cada generación, el orden es: **selección parental → mutación → muestreo/formación de la nueva generación**, conforme a RC2.

Sea pₜ la frecuencia parental del alelo 1 seleccionado. La frecuencia después de selección es:

\[
p_{sel}=\frac{p_t(1+s)}{1+sp_t}.
\]

La mutación simétrica 0↔1 produce:

\[
q_t=\mu+(1-2\mu)p_{sel}.
\]

La nueva generación se forma por muestreo Wright–Fisher con reemplazo:

\[
K_{t+1}\mid p_t\sim\operatorname{Binomial}(N,q_t),\qquad
p_{t+1}=K_{t+1}/N.
\]

Por tanto:

\[
E[p_{t+1}\mid p_t]=q_t,\qquad
Var(p_{t+1}\mid p_t)=q_t(1-q_t)/N.
\]

La binomial es exacta bajo el supuesto de N descendientes condicionalmente independientes, cada uno con probabilidad qₜ de portar el alelo 1. Una implementación que muestree primero parentales y luego aplique mutaciones independientes puede ser equivalente en distribución, pero el orden normativo de RC2 se mantiene para conformidad y trazabilidad.

La prueba de transición evalúa la distribución condicional de un paso. No demuestra por sí sola la distribución de trayectorias a G generaciones.

## 3. Referencias y límites

Se distinguen tres objetos:

1. **Referencia analítica condicional:** qₜ y qₜ(1−qₜ)/N. Es exacta para el paso definido.
2. **Trayectoria de campo medio:** iteración determinista pₜ₊₁=qₜ. No es la esperanza exacta de la trayectoria estocástica a largo plazo cuando interviene selección no lineal.
3. **Referencia estocástica final:** distribución Monte Carlo del proceso completo, generada por una implementación independiente, revisada y validada por controles. Debe documentar algoritmo, PRNG, semillas, error Monte Carlo e incertidumbre.

Una RMC no se convierte en verdad independiente por ser grande ni por estar escrita en otro lenguaje. Debe evitar compartir código de actualización con el simulador evaluado y someterse a controles analíticos y negativos. No se fija aquí un millón de réplicas: el tamaño se determinará mediante precisión Monte Carlo, coste y plan de análisis. No se validará la RMC exigiendo igualdad con la trayectoria determinista de campo medio.

## 4. D1 y D2. Márgenes

\(\delta_{ref}\) y \(\delta_{eq}\) permanecen **PENDING_JUSTIFICATION**.

Los valores preliminares 0.05 y 0.03 no se adoptan. Una diferencia de frecuencia no tiene significado universal independiente del contexto, y el ruido de deriva no se define mediante un margen elegido por juicio. Antes de fijarlos se requiere: resultado y escala, uso previsto, interpretación práctica, justificación externa al piloto, análisis de sensibilidad y regla confirmatoria.

Sin margen defendible no se declarará fidelidad o equivalencia por umbral. El resultado será `UNDETERMINED`.

## 5. Diseño, aleatoriedad y unidad experimental

La unidad inferencial para resultados evolutivos es la trayectoria poblacional independiente. Los loci ligados dentro de una trayectoria no aumentan el número de réplicas.

Se registrarán semilla maestra, derivación de streams, PRNG, versión, configuración, estado inicial y asignación de stream por réplica. `SeedSequence` permite derivar streams reproducibles; no es un PRNG criptográfico. SHA-256 puede derivar una semilla, pero tampoco convierte al generador en criptográfico.

Réplicas estocásticas independientes y repeticiones técnicas se analizarán por separado. Las repeticiones técnicas no aumentan n inferencial.

El tamaño confirmatorio, potencia, precisión, nivel α, multiplicidad y regla de ampliación muestral quedan pendientes de un plan específico. Cualquier ampliación deberá estar definida antes de observar resultados confirmatorios.

## 6. Métricas

- **Rendimiento:** tiempo absoluto, organismos-generaciones por segundo, memoria y condiciones de hardware. Separado de fidelidad.
- **Transición:** distribución condicional de K, media y varianza frente a la binomial analítica.
- **Distribución final:** cuantiles, media, varianza, pérdida y fijación, comparados con referencia estocástica validada cuando exista.
- **Robustez/sensibilidad:** perturbaciones y rangos fijados antes del análisis confirmatorio.
- **Hitchhiking:** resultado descriptivo del genoma ligado; no es un control neutral ni una réplica independiente.

Se reportarán resultados por réplica, incertidumbre, datos inválidos y motivos. La ausencia de significación no demuestra equivalencia.

## 7. Estados de decisión

- **ACCEPT:** referencia, criterio y procedimiento preestablecidos; evidencia satisface el criterio.
- **REJECT:** prueba válida contradice el criterio o falla un control relevante.
- **UNDETERMINED:** falta referencia validada, margen defendible, precisión o información suficiente.
- **NOT EVALUABLE:** la prueba no pudo ejecutarse o los datos requeridos no existen.

Un control negativo fallido invalida la interpretación de las métricas que protege hasta investigar la causa.

## 8. Fase 1 ejecutable y alcance del workflow

Se añadieron casos analíticos ilustrativos para transición haploide con mutación simétrica, haploide con mutación direccional y diploide con selección aditiva por genotipo: [D7 Transition Cases v0.1](EVOCOMP-001-D7-TRANSITION-CASES-v0.1.md). Los dos últimos son extensiones y no modifican el modelo haploide RC2. Estos ejemplos verifican cálculos puntuales; no constituyen la matriz de transición enumerada ni la referencia estocástica final de D7. Se abrió el prototipo [D7-DIST-001](EVOCOMP-001-D7-DIST-001-v0.1.md): propagación adaptativa sin matriz densa, con colas omitidas contabilizadas y sin renormalización. Su CI inicial pasó; esto valida los controles pequeños implementados, no la viabilidad para N=10,000 y G=10,000 ni una distribución final aceptada.

El primer workflow automatizado comprobará:
- fórmulas de selección y mutación;
- límites y casos de borde;
- media y varianza de transiciones binomiales condicionales mediante un test Monte Carlo de una generación con semilla fija;
- reproducibilidad del test bajo la configuración fijada.

El test CI es una prueba de software y de transición, no una prueba confirmatoria del SAP ni validación de la distribución final. Sus umbrales internos son criterios de regresión del test, no márgenes científicos D1/D2.

Quedan fuera de esta primera ejecución: genoma completo de 1,000 loci, 10,000 generaciones, referencia Monte Carlo final, equivalencia entre simuladores y afirmaciones biológicas.

## 9. Sensibilidad

Cuando existan márgenes justificados, se evaluará una rejilla predeclarada menor/mayor alrededor del valor defendido. La rejilla describe dependencia de la decisión, no selecciona el margen correcto.

Se variarán parámetros uno a la vez y combinaciones justificadas, con rangos registrados antes del análisis confirmatorio. Se informará cambio, incertidumbre y estabilidad de la conclusión. Los análisis alternativos serán exploratorios y no sustituirán el análisis primario.

## 10. Estado de cierre

| Elemento | Estado |
|---|---|
| D3: modelo base | ESPECIFICADO conforme a RC2 |
| D4: transición condicional | ESPECIFICADA analíticamente |
| D7: casos analíticos ilustrativos | DOCUMENTADOS y cubiertos por tests numéricos |
| D7-DIST-001: propagador truncado | PROTOTIPO IMPLEMENTADO; 5 tests PASS; coste objetivo y convergencia global pendientes |\n| D7: referencia estocástica final | PENDIENTE de validación; el prototipo no se acepta aún como referencia final |
| D1: margen de fidelidad | PENDING_JUSTIFICATION |
| D2: margen de equivalencia | PENDING_JUSTIFICATION |
| Tamaño confirmatorio / potencia / α | PENDIENTE |
| Workflow de transición | Primera fase ejecutable |
| Validación biológica | FUERA DEL ALCANCE |

**NO EVIDENCE → NO ACCEPTANCE.**
