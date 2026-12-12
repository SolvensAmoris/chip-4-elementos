# SIEA-001 | METR-Anthropic source-claim matrix v0.3

**Estado:** MATRIZ INICIAL CONSTRUIDA; COTEJO PARCIAL; PENDIENTE DE REVISIÓN HUMANA CELDA POR CELDA.  
**Caso:** `METR-ANTHROPIC-2026-12`  
**Versión del expediente:** `v0.4-import.2`  
**Fecha de registro:** 2026-12-12  
**Base:** `main` en `bd51420dc269de3e4cd43735b5edc61d762e9031`

## 1. Cobertura estructural

| Elemento | Conteo |
|---|---:|
| DocSource | 8 |
| DocClaim | 17 |
| Pares potenciales | 136 |
| Checks registrados | 136 |
| FOUND con localizador | 21 |
| NOT_CHECKED explícitos | 115 |
| NOT_FOUND | 0 |
| NOT_APPLICABLE | 0 |

La matriz registra el producto cartesiano de las 17 afirmaciones y las 8 fuentes. No se ha supuesto que los 136 pares sean igualmente pertinentes ni que deban producir hallazgos positivos o negativos.

## 2. Regla de clasificación aplicada

- **FOUND:** se cotejó el pasaje público identificado y se añadió un localizador de línea o sección. El localizador identifica dónde se sostiene la atribución; no valida automáticamente la verdad material de la afirmación.
- **NOT_CHECKED:** no se realizó búsqueda para ese par en esta iteración. Se registra para impedir que una celda vacía se interprete como omisión o como resultado negativo.
- **NOT_FOUND:** no se asignó a ninguna celda. No se usó la falta de cotejo como sustituto de una búsqueda.
- **NOT_APPLICABLE:** no se asignó. El adaptador v0.1.1 no contempla este resultado. Por tanto, esta versión no declara ningún par como intrínsecamente no cotejable.

## 3. Pares cotejados

Los 21 pares FOUND corresponden a las relaciones de procedencia ya presentes en el expediente. Cada uno contiene un localizador directo en `source_claim_checks`.

| Claim | Fuente | Localizador |
|---|---|---|
| A3 | F1 | https://www.anthropic.com/news/an-update-on-independent-evaluators#L57-L60 |
| A5 | F2 | https://metr.org/blog/2026-11-05-anthropic-ai-rd-acceleration-assessment/#L145-L156 |
| A7 | F2 | https://metr.org/blog/2026-11-05-anthropic-ai-rd-acceleration-assessment/#L154-L156 |
| A9 | F2 | https://metr.org/blog/2026-11-05-anthropic-ai-rd-acceleration-assessment/#L158-L162 |
| A10 | F2 | https://metr.org/blog/2026-11-05-anthropic-ai-rd-acceleration-assessment/#L47-L50 |
| A16 | F2 | https://metr.org/blog/2026-11-05-anthropic-ai-rd-acceleration-assessment/#L531-L534 |
| A30 | F6 | https://darioamodei.com/post/we-must-pace-the-frontier#L58-L58 |
| A41 | F2 | https://metr.org/blog/2026-11-05-anthropic-ai-rd-acceleration-assessment/#L145-L156 |
| A2 | F1 | https://www.anthropic.com/news/an-update-on-independent-evaluators#L59-L68 |
| A14 | F2 | https://metr.org/blog/2026-11-05-anthropic-ai-rd-acceleration-assessment/#L547-L549 |
| A28 | F4 | https://metr.org/blog/2026-10-14-our-approach-to-risk-assessment/#L97-L99 |
| A37 | F9-REUTERS | https://www.investing.com/news/stock-market-news/anthropic-ceo-amodei-calls-for-global-verifiable-ai-pause-including-china-5069910#L43-L48 |
| A37 | F9-AA | https://aa.com.tr/en/science-technology/anthropic-ceo-says-us-should-only-pause-ai-development-if-china-joins/4150257#L46-L55 |
| A37 | F9-EDGE | https://theedgemalaysia.com/node/828752#L14-L20 |
| D2-C1 | F2 | https://metr.org/blog/2026-11-05-anthropic-ai-rd-acceleration-assessment/#L54-L59 |
| D2-C2 | F2 | https://metr.org/blog/2026-11-05-anthropic-ai-rd-acceleration-assessment/#L61-L64 |
| D3-C1 | F9-REUTERS | https://www.investing.com/news/stock-market-news/anthropic-ceo-amodei-calls-for-global-verifiable-ai-pause-including-china-5069910#L20-L26; https://www.investing.com/news/stock-market-news/anthropic-ceo-amodei-calls-for-global-verifiable-ai-pause-including-china-5069910#L47-L48 |
| D3-C1 | F9-AA | https://aa.com.tr/en/science-technology/anthropic-ceo-says-us-should-only-pause-ai-development-if-china-joins/4150257#L44-L54 |
| D3-C1 | F9-EDGE | https://theedgemalaysia.com/node/828752#L14-L15 |
| D4-C1 | F5 | https://labs.cloudsecurityalliance.org/research/csa-research-note-embedded-independent-evaluators-governance/#L12-L22 |
| D4-C2 | F1 | https://www.anthropic.com/news/an-update-on-independent-evaluators#L62-L68 |

## 4. Límites que permanecen abiertos

1. Los 115 pares NOT_CHECKED no se han examinado. No se puede afirmar que sean irrelevantes, no cotejables o que no contengan evidencia.
2. No se ha recuperado el post original de X citado por las fuentes F9. Para A37 y D3-C1, los hallazgos son atribuciones secundarias concordantes, no autenticación directa del post.
3. F5 declara que su descripción de los términos del programa se basa en Anthropic; no constituye corroboración independiente de F1.
4. F2 es la fuente primaria para lo que METR informa sobre su propio encargo. La revisión pública no sustituye el acceso a evidencia interna redactada.
5. Los localizadores web identifican pasajes visibles en las versiones consultadas; no preservan por sí solos una copia inmutable de cada página.

## 5. Interpretación

Esta versión **no es una matriz de verificación completa**. Es una matriz de cobertura explícita que transforma las 21 relaciones existentes en 21 cotejos con localizador y hace visibles las 115 celdas aún no examinadas.

No se elevó ni degradó ningún `doc_status`. No se añadieron discrepancias. No se infirió corroboración independiente por multiplicidad de URLs. La importación no equivale a validación de afirmaciones ni a autorización de publicación.

## 6. Siguiente paso de revisión

La revisión humana debe comprobar los 21 FOUND contra el texto fuente y decidir, para cada uno de los 115 NOT_CHECKED, si corresponde:
- ejecutar un cotejo y registrar FOUND o NOT_FOUND con alcance y método;
- mantener NOT_CHECKED por falta de acceso o prioridad;
- proponer una extensión del contrato si se necesita expresar NOT_APPLICABLE de forma tipada.

**Principio:** relación de procedencia ≠ resultado de cotejo. NOT_CHECKED ≠ NOT_FOUND. Registro íntegro ≠ verdad material.
