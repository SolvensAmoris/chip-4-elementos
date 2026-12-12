# EVOCOMP-001 | D7-DIST-001: propagación de distribución v0.1

**Estado:** prototipo numérico; no validado para el horizonte objetivo G=10,000.  
**Modelo:** locus seleccionado haploide RC2, población finita Wright–Fisher.  
**No cubre:** genoma de 1,000 loci, hitchhiking, equivalencia entre simuladores ni validez biológica.

## 1. Pregunta computacional

Obtener una aproximación controlada a la distribución de (K_G), el número de copias del alelo 1 en el locus seleccionado, sin materializar una matriz densa de transición de tamaño ((N+1)^2).

La cadena finita definida por RC2 tiene estados (k\in\{0,\ldots,N\}) y transición:

\[
q_k=\mu+(1-2\mu)\frac{(k/N)(1+s)}{1+s(k/N)},
\qquad K_{t+1}\mid K_t=k\sim\operatorname{Binomial}(N,q_k).
\]

La distribución exacta de la cadena es el objeto matemático de referencia. Este algoritmo truncado es una aproximación numérica de ese objeto, no una nueva verdad de referencia.

## 2. Método implementado

Para cada estado parental con masa positiva:

1. Calcular (q_k) con el oráculo RC2 existente.
2. Obtener límites binomiales mediante cuantiles (\alpha/2) y (1-\alpha/2), usando SciPy.
3. Propagar únicamente las probabilidades entre esos límites.
4. Calcular las colas omitidas con CDF y SF y acumular su masa ponderada.
5. No renormalizar las probabilidades retenidas.

El parámetro `row_tail_budget` limita la masa omitida por fila condicional. La cota conservadora del total omitido satisface:

\[
\epsilon_{global}\leq G\,\epsilon_{row}.
\]

Es una cota de diseño, no una garantía de error de redondeo. La implementación también informa el error de balance de masa observado.

## 3. Qué informa el prototipo

- Probabilidades retenidas por estado final.
- Masa omitida acumulada, sin redistribuirla.
- Masa omitida por generación.
- Número de estados activos por generación.
- Error de balance entre masa retenida y omitida.

No presenta cuantiles o momentos como si fueran exactos cuando hay masa omitida. Tampoco interpreta (K_G=0) o (K_G=N) como fijación absorbente: con mutación positiva ambos estados pueden abandonarse.

## 4. Controles

Los tests comparan el propagador truncado con una propagación completa para N pequeño, verifican el presupuesto de masa, prueban sensibilidad al endurecer la tolerancia y comprueban entradas inválidas.

La distancia L1 entre la distribución exacta pequeña y la aproximada debe quedar acotada por dos veces la masa omitida, más una tolerancia explícita de redondeo.

## 5. Límites y siguiente fase

No se presupone que el soporte activo permanezca estrecho. La cantidad de estados puede crecer y el coste puede volverse prohibitivo incluso sin matriz densa. El horizonte G=10,000 con N=10,000 queda **NO DEMOSTRADO** hasta medir:

- tiempo total y por generación;
- máximo de estados activos;
- memoria máxima;
- masa omitida acumulada;
- convergencia al reducir `row_tail_budget`;
- estabilidad de métricas bajo tolerancias más estrictas.

La primera prueba de rendimiento deberá avanzar por horizontes crecientes y detenerse ante límites de recursos predeclarados. No se extrapolará linealmente sin evidencia.

**Criterio:** no aceptar la distribución final mientras no existan controles de masa, convergencia y coste reproducibles.

**NO EVIDENCE → NO ACCEPTANCE.**
