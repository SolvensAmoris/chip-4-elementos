# EVOCOMP-001 | D7: casos analíticos de transición v0.1

**Estado:** ejemplos de verificación aritmética y especificación. No constituyen validación de trayectorias ni cambian el modelo normativo RC2.

## 1. Convenciones

Se distingue la probabilidad de portar el alelo (A), denominada (q_A), de la frecuencia del alelo alternativo (a), que es (1-q_A). Para una población haploide de tamaño (N), el conteo siguiente es (K_{t+1}\sim\operatorname{Binomial}(N,q_A)). Para una población diploide de (N) individuos, el conteo de copias génicas se expresa sobre (2N) copias, bajo muestreo independiente de gametos en el modelo especificado.

La media y varianza binomiales son:
\[
E[K]=nq_A,\qquad \operatorname{Var}(K)=nq_A(1-q_A).
\]

## 2. D7-SYM-001: haploide, mutación simétrica

**Parámetros:** (p_t=0.3), (s=0.2), (mu=0.01), (N=10). Selección haploide con aptitudes (w_A=1+s), (w_a=1), seguida de mutación simétrica.

\[
p_{sel}=\frac{0.3(1.2)}{1+0.2(0.3)}
=\frac{18}{53}\approx0.3396226415.
\]
\[
q_A=\mu+(1-2\mu)p_{sel}
=0.01+0.98\frac{18}{53}
=\frac{1817}{5300}\approx0.3428301887.
\]

Por tanto:
\[
K_{t+1}\sim\operatorname{Binomial}(10,0.3428301887),
\]
\[
E[K_{t+1}]\approx3.428301887,\qquad
\operatorname{Var}(K_{t+1})\approx2.252976504.
\]

**Relación con RC2:** usa el mismo mecanismo haploide y mutación simétrica. Los valores numéricos son un caso ilustrativo; no sustituyen los parámetros normativos de RC2.

## 3. D7-ASYM-001: haploide, mutación direccional

Se conservan (p_t=0.3), (s=0.2), (N=10), pero se reemplaza la mutación simétrica por tasas direccionales: (mu_{Aa}=0.02) y (mu_{aA}=0.005).

\[
q_A=(1-\mu_{Aa})p_{sel}+\mu_{aA}(1-p_{sel})
\]
\[
=0.98\frac{18}{53}+0.005\frac{35}{53}
=\frac{17.815}{53}
=\frac{3563}{10600}
\approx0.3361320755.
\]

Así:
\[
K_{t+1}\sim\operatorname{Binomial}(10,0.3361320755),
\]
\[
E[K_{t+1}]\approx3.361320755,\qquad
\operatorname{Var}(K_{t+1})\approx2.231473033.
\]

**Corrección importante:** el valor (q_A\approx0.3361321) del cálculo original era correcto. Una corrección posterior que lo cambió a aproximadamente (0.335283) fue errónea. También debe evitarse llamar (q) a la frecuencia de (a) en una ecuación y a la probabilidad de (A) en otra sin cambiar el subíndice o la definición.

## 4. D7-DIP-001: diploide, selección aditiva por genotipo

Este es un modelo distinto, no una reescritura del caso haploide RC2. Supone apareamiento aleatorio y equilibrio de Hardy–Weinberg antes de selección, con (p=0.3), (N=10) individuos diploides, (s=0.2), (\mu_{Aa}=0.02) y (\mu_{aA}=0.005).

Las aptitudes son (w_{aa}=1), (w_{Aa}=1+s/2=1.1) y (w_{AA}=1+s=1.2). Las frecuencias genotípicas previas a selección son (0.49), (0.42) y (0.09), respectivamente. La aptitud media es:
\[
\bar w=0.49(1)+0.42(1.1)+0.09(1.2)=1.06.
\]

La frecuencia gamética de (A) tras selección es:
\[
p_{sel}=\frac{p^2w_{AA}+p(1-p)w_{Aa}}{\bar w}
=\frac{0.09(1.2)+0.21(1.1)}{1.06}
\approx0.3198113208.
\]

Tras mutación direccional:
\[
q_A=0.98p_{sel}+0.005(1-p_{sel})
\approx0.3168160377.
\]

Bajo muestreo Wright–Fisher de (2N=20) copias génicas:
\[
K_{t+1}\sim\operatorname{Binomial}(20,0.3168160377),
\]
\[
E[K_{t+1}]\approx6.336320755,\qquad
\operatorname{Var}(K_{t+1})\approx4.328872719.
\]

**Supuesto que no debe omitirse:** conocer solo (p) no determina las frecuencias genotípicas diploides. Aquí se usó Hardy–Weinberg antes de selección. Sin ese supuesto, se necesitan las frecuencias genotípicas observadas o un modelo de apareamiento explícito.

## 5. Clasificación y alcance

| Caso | Modelo | Relación con RC2 |
|---|---|---|
| D7-SYM-001 | Haploide, selección y mutación simétrica | Compatible en estructura |
| D7-ASYM-001 | Haploide, mutación direccional | Extensión |
| D7-DIP-001 | Diploide, selección aditiva por genotipo | Modelo alternativo |

Estos cálculos verifican fórmulas y aritmética de una transición bajo los supuestos indicados. No prueban la matriz de transición completa, la propagación temporal, la distribución a (G=10{,}000), los loci ligados, la equivalencia entre simuladores ni la validez biológica.

**NO EVIDENCE → NO ACCEPTANCE.**
