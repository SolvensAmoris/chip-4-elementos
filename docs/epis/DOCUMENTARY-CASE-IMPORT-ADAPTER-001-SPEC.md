# DOCUMENTARY-CASE-IMPORT-ADAPTER-001 — Especificación del adaptador de ingestión

**Namespace:** `starkcore-doc.adapter`  
**Versión:** 0.1.1  
**Contrato destino:** DOCUMENTARY-CASE-IMPORT-001 v0.1.2  
**Motor destino:** EPIS-001  
**Estado:** IMPLEMENTACIÓN INICIAL PUBLICADA / 36 PRUEBAS INTEGRADAS PASS / SQLITE LOCAL PROBADO / LÍMITES DE INTEGRACIÓN ABIERTOS  
**Repositorio:** `SolvensAmoris/chip-4-elementos`  
**Autor:** Luis Alberto Burciaga Miker

## 1. Propósito y límite

Definir la transformación determinista de un paquete de intercambio documental (JSON de entrada) hacia los objetos del contrato DOCUMENTARY-CASE-IMPORT-001 v0.1.1.

El adaptador:
1. valida el sobre de entrada y su versión;
2. conserva por separado cada publicación, documento y fuente;
3. valida las referencias entre afirmaciones y fuentes;
4. registra verificaciones de afirmación contra fuente sin propagar estados entre fuentes;
5. transforma los datos aceptados a DocCase, Publication, DocClaim, DocSource, DocRelation, DocDiscrepancy, DocLimitation y DocChange;
6. ejecuta preflight del contrato destino;
7. solicita el registro del paquete solo si el preflight termina correctamente.

El adaptador no decide la verdad, no autentica por sí solo cuentas de redes sociales, no resuelve discrepancias por similitud textual y no autoriza respuestas. La importación no implica que una afirmación haya sido validada.

## 2. Invariantes no negociables

- `SOURCE_i ≠ SOURCE_j`: PDF, artículo web y post de X son objetos separados aunque compartan título, contenido o campaña.
- `CLAIM ≠ SOURCE`: una afirmación puede relacionarse con varias fuentes, y una fuente puede apoyar, contradecir, contextualizar o no establecer una afirmación.
- `FOUND_IN(source)` no implica `FOUND_IN(other_source)`.
- `NOT_FOUND_IN(source)` no implica falsedad ni ausencia universal; solo describe el resultado de una búsqueda con alcance declarado.
- `INSCRITO` en una captura no se convierte en `CORROBORADO` por aparecer en otra fuente relacionada.
- La atribución visible de autoría no equivale a autenticación independiente de identidad.
- El campo de entrada nunca ordena la emisión de eventos. El adaptador decide el resultado después del preflight.
- Ningún resultado documental se traduce automáticamente a EPIS `VALID` o `AUTHORIZED`.
- No se escribe en EventLedger si el preflight falla.
- No se modifica el receptor externo de Criptocromo.

## 3. Sobre de intercambio

El JSON conceptual del expediente se acepta únicamente dentro de un sobre versionado. Esquema lógico mínimo:

```json
{
  "adapter_schema": "DOCUMENTARY-CASE-IMPORT-ADAPTER-001",
  "adapter_version": "0.1.1",
  "target_contract": "DOCUMENTARY-CASE-IMPORT-001",
  "target_contract_version": "0.1.2",
  "doc_case": {},
  "doc_sources": [],
  "publications": [],
  "doc_claims": [],
  "source_claim_checks": [],
  "doc_relations": [],
  "doc_discrepancies": [],
  "doc_limitations": [],
  "doc_changes": []
}
```

Todos los arrays son explícitos, incluso si están vacíos. Campos desconocidos no se descartan silenciosamente: el modo estricto los rechaza o los registra como extensión no procesada y bloquea la importación. No se aceptan claves duplicadas en objetos JSON.

### 3.1 Campos prohibidos como autoridad de ejecución

El adaptador rechaza o ignora con error fatal cualquier instrucción de entrada que pretenda decidir el resultado del proceso, incluidos:
- `event_emitted`;
- `epis_status`;
- `authorization_granted`;
- `claim_validated`;
- `preflight_passed`;
- hashes de salida presentados como ya calculados por el adaptador.

Los hashes recibidos de archivos originales pueden conservarse como metadatos de fuente; no sustituyen el hash canónico que calcula el adaptador sobre el paquete transformado.

## 4. Objetos de entrada y transformación

### 4.1 doc_case → DocCase

Mapeo directo, sujeto a normalización y validación:
- `case_id`, `title`, `version`;
- `scope_in` y `scope_out` separados;
- `created_at`, `cutoff_at`, `epis_version`;
- `status` se mapea a DRAFT, AUDITED_DRAFT o CLOSED del contrato destino.

No se acepta `BORRADOR_AUDITADO` como valor destino literal. Debe mapearse explícitamente a `AUDITED_DRAFT`. No se infiere CLOSED por tener un informe final.

### 4.2 publications[] → Publication

Cada publicación tiene un `publication_id` único, plataforma, URL canónica si se conoce, autor atribuido, fecha publicada si está disponible, fecha de captura, texto exacto, hash de captura y capture_status.

Para una captura de X:
- la cuenta visible se conserva como `author_attributed`;
- la verificación visual de insignia se registra como nota de captura;
- sin permalink y metadatos recuperados, `canonical_url` queda ausente;
- texto oculto, recortado u obstruido no se reconstruye;
- `capture_status=PARTIAL` si el post no está íntegro.

El hash identifica los bytes preservados de la captura o la representación canónica del texto capturado, según se declare. No acredita que X haya servido ese contenido ni que la cuenta pertenezca realmente a la persona atribuida.

### 4.3 doc_sources[] → DocSource

Mapeo de tipos de fuente permitido:

| Tipo de intercambio | Tipo destino |
|---|---|
| `PRIMARIA_OFICIAL` | `PRIMARY_OFFICIAL` |
| `PRIMARIA_ORIGINADOR` | `PRIMARY_ORIGINATOR` |
| `PRIMARIA_OBSERVADOR` | `PRIMARY_OBSERVER` |
| `SECUNDARIA` | `SECONDARY` |
| `SECUNDARIA_AGENCIA` | `SECONDARY_AGENCY` |
| `DATASET` | `DATASET` |
| `OTRA` | `OTHER` |

Mapeo de acceso:

| Estado de intercambio | Estado destino |
|---|---|
| `LEIDO_COMPLETO` | `READ_COMPLETE` |
| `CONSULTADO` | `CONSULTED` |
| `NO_RECUPERADO` | `NOT_RETRIEVED` |
| `INACCESIBLE` | `INACCESSIBLE` |
| `PARCIAL` | `PARTIAL` |

Un valor desconocido bloquea la importación. El adaptador no convierte `LEIDO_COMPLETO` en una afirmación sobre veracidad; solo representa el alcance de acceso declarado y comprobable en la traza.

### 4.4 doc_claims[] → DocClaim

Cada claim requiere:
- ID único;
- texto literal o paráfrasis marcada;
- tipo de claim;
- atribución;
- estado documental válido del contrato;
- referencias a relaciones y limitaciones;
- justificación del estado.

No se permite un estado compuesto ambiguo como `CORROBORADO_EN_BLOG` en el campo global `doc_status`. El estado global se asigna después de evaluar el conjunto de relaciones y limitaciones. Los resultados específicos por fuente se almacenan en `source_claim_checks` y en las relaciones asociadas.

### 4.5 source_claim_checks[] → traza de verificación por fuente

Objeto de intercambio requerido para conservar el resultado de cotejo literal o semántico de cada claim frente a cada fuente:

```json
{
  "check_id": "SC-A2-PDF",
  "claim_id": "A2",
  "source_id": "F-PDF-01",
  "check_type": "EXACT_TEXT_SEARCH",
  "result": "NOT_FOUND",
  "search_scope": "Texto extraído completo del PDF de 59 páginas",
  "method": "Búsqueda literal de la frase exacta",
  "checked_at": "2026-12-08T00:00:00Z",
  "evidence_locator": null,
  "notes": "No localizada en el texto extraído consultado"
}
```

Valores de `result`:
- `FOUND`: coincidencia identificada; requiere localizador.
- `NOT_FOUND`: no localizada dentro del alcance descrito; requiere alcance y método.
- `NOT_CHECKED`: no se ejecutó cotejo.
- `INACCESSIBLE`: la fuente no permitió realizar el cotejo.
- `AMBIGUOUS`: resultados insuficientes para resolver coincidencia.

`NOT_FOUND` no significa que la afirmación sea falsa ni que la frase no exista en cualquier versión, anexo o representación alternativa. Un resultado sin método o alcance se considera incompleto.

Cada check genera una relación:
- FOUND → SUPPORTS o DIRECT_ATTRIBUTION, según lo que se haya comprobado.
- NOT_FOUND → DOES_NOT_ESTABLISH, nunca CONTRADICTS por defecto.
- NOT_CHECKED / INACCESSIBLE / AMBIGUOUS → DOES_NOT_ESTABLISH y limitación explícita.

El tipo de búsqueda (literal, frase normalizada, paráfrasis, tabla, OCR, transcripción) debe declararse. Una búsqueda literal no prueba ausencia semántica.

### 4.6 doc_relations[] → DocRelation

Cada relación debe resolver IDs existentes y usar los tipos del contrato destino. El índice `relation_ids` de cada claim debe coincidir exactamente con todas las relaciones cuyo `claim_id` apunta a ese claim. No se infiere INDEPENDENT_CORROBORATION por tener dos URLs. La independencia de origen requiere una justificación explícita.

### 4.7 doc_discrepancies[], doc_limitations[] y doc_changes[]

Las discrepancias se validan como objetos de primera clase, no como notas narrativas. Cada DocDiscrepancy exige:
- ID único y tipo explícito;
- descripción concreta del desajuste;
- al menos una afirmación, una fuente y una relación;
- referencias resolubles y coherentes: cada relación debe pertenecer al conjunto de claims y sources declarado;
- estado OPEN, RESOLVED o PRESERVED_TENSION;
- nota y fecha de tratamiento cuando el estado no sea OPEN.

El adaptador rechaza estados desconocidos, arrays vacíos, referencias inexistentes, relaciones ajenas al conjunto declarado y metadatos de resolución incompatibles con OPEN. Para RESOLVED y PRESERVED_TENSION exige resolución documentada y fecha ISO-8601. No deduce discrepancias por NOT_FOUND ni cambia automáticamente los estados documentales de los claims.

Las discrepancias preservadas no se eliminan por el hecho de que dos fuentes tengan relación temática. Las correcciones requieren historial append-only y referencias a la formulación previa.

## 5. Regla de cálculo de estado documental

El adaptador no asigna `CORROBORADO` porque exista una cadena coincidente. Debe comprobarse:
1. que el claim esté delimitado y no combine varias proposiciones;
2. que exista una relación de apoyo pertinente;
3. que la fuente haya sido recuperada con acceso suficiente;
4. que el localizador permita revisar el pasaje;
5. que el pasaje sostenga la formulación exacta y no solo una versión más débil;
6. que las limitaciones no impongan un techo inferior;
7. que no se esté confundiendo la declaración de un emisor con la verdad material declarada.

Si una fuente oficial dice que una organización propone una política, la fuente puede corroborar que la organización hizo esa propuesta. No demuestra por sí sola que la política sea eficaz, necesaria o verdadera.

Cuando un claim se evalúa contra varias fuentes, el informe conserva el vector de resultados por fuente. El estado global no reemplaza ese vector. Si la afirmación solo queda demostrada para una fuente concreta, la conclusión se redacta con ese alcance.

## 6. Fixture de referencia: Microsoft AI Safety (2026-12)

### 6.1 Fuentes como objetos independientes

| ID | Objeto | Tipo | Estado de captura |
|---|---|---|---|
| F-PDF-01 | White paper *AI Safety Can’t Wait: A framework for bold action to protect the public* | PRIMARY_OFFICIAL | READ_COMPLETE, según expediente de revisión; preservar hash/versión exacta del PDF |
| F-BLOG-01 | Artículo oficial del blog de Microsoft firmado por Brad Smith, 8 dic 2026 | PRIMARY_OFFICIAL | READ_COMPLETE, según inspección de la página; conservar URL y fecha de acceso |
| F-X-01 | Post atribuido a `@satyanadella`, representado por captura suministrada | PRIMARY_ORIGINATOR solo respecto del post atribuido; identidad pendiente | PARTIAL; permalink y metadatos originales pendientes |

La etiqueta PRIMARY_ORIGINATOR para F-X-01 describe la naturaleza de un post directo si se autentica el origen. Mientras no exista permalink, el expediente debe marcar la atribución como visualmente observada y no autenticada de manera independiente. Si la política del proyecto requiere autenticación antes de asignar ese tipo, usar OTHER hasta verificar.

No describir automáticamente F-BLOG-01 como “resumen ejecutivo del PDF” ni F-X-01 como “mapa del mapa”. Esas son interpretaciones posibles, no relaciones documentales probadas por compartir tema o cinco frentes. La relación exacta debe establecerse claim por claim mediante comparación textual y estructural.

### 6.2 Claims mínimos del fixture

**A1 — Separación entre inteligencia y autoridad**
- Claim: Microsoft propone separar la inteligencia del agente de la autoridad sobre datos, herramientas, credenciales y acciones consecuenciales.
- Fuente inicial: F-PDF-01.
- Estado esperado: CORROBORADO solo para la existencia de esa propuesta en el PDF, con localizador de página/sección.
- Límite: no significa adopción ni validación de StarkCore.

**A2 — “The AI sector will not save itself”**
- Claim literal: la frase aparece como encabezado en F-BLOG-01.
- Check esperado: F-BLOG-01 = FOUND, con localizador al encabezado; F-PDF-01 = NOT_FOUND solo si se documenta la búsqueda literal sobre la versión completa consultada.
- Estado global: CORROBORADO como cita del artículo web, nunca como cita del PDF. Añadir limitación de alcance si la inspección del PDF no cubrió texto embebido/OCR/anexos.
- La paráfrasis “el sector no puede depender únicamente de sí mismo” es otro claim; no fusionarlo con la cita literal.

**A2b — “Self-regulation, while vital, seldom sustains public trust”**
- Mismo procedimiento que A2, con su propio ID y localizadores.
- No atribuir al PDF salvo cotejo directo positivo.

**A3 — Cinco frentes en el post**
- Claim: la captura muestra una publicación atribuida a la cuenta `@satyanadella` que anuncia cinco frentes de acción.
- F-X-01: INSCRITO como contenido visible de una captura parcial.
- Límite: la captura muestra cuatro puntos completos y el comienzo del quinto parcialmente obstruido; no se afirma que los cinco puntos completos hayan sido preservados en la captura.
- F-BLOG-01: relación de comparación solo después de cotejo de los cinco puntos completos.
- No describir el post como “cuatro puntos” ni afirmar que la captura prueba íntegramente el quinto. Tampoco usar la captura como prueba de la política formal de Microsoft.

### 6.3 Resultado de importación esperado

Si el paquete cumple el esquema y el preflight:
- un único evento `DOCUMENTARY_CASE_IMPORTED`;
- tres fuentes separadas;
- claims y relaciones con referencias resolubles;
- checks por claim y fuente;
- discrepancias preservadas;
- ninguna emisión de `CLAIM_VALIDATED`, `AUTHORIZATION_GRANTED` ni un estado EPIS de verdad.

El evento indica exclusivamente que el paquete documental superó el preflight estructural y fue inscrito.

## 7. Preflight del adaptador

Orden obligatorio:

1. Parsear JSON con rechazo de claves duplicadas.
2. Validar `adapter_schema`, versión y contrato destino.
3. Rechazar campos prohibidos de autoridad de ejecución.
4. Validar tipos, enums, IDs únicos y referencias.
5. Validar cada publicación y su estado de captura.
6. Validar fuente y metadatos de acceso.
7. Validar cada claim y su atribución.
8. Validar checks por claim-fuente, método, alcance y localizador.
9. Derivar DocRelation sin promoción de estados.
10. Validar discrepancias, limitaciones y cambios.
11. Construir objetos destino conforme a DOCUMENTARY-CASE-IMPORT-001 v0.1.1.
12. Serializar canónicamente y calcular hash.
13. Ejecutar preflight completo del contrato destino.
14. Si pasa, solicitar una única escritura del evento permitido. Si falla, no escribir evento de importación exitosa y producir un informe local de fallo.

Un error en cualquier paso bloquea la escritura. No hay importación parcial silenciosa. La recuperación se hace corrigiendo el paquete y generando una nueva versión con DocChange.

## 8. Pruebas adversariales del adaptador

| ID | Entrada adversarial | Resultado esperado |
|---|---|---|
| ADP-T01 | `event_emitted=DOCUMENTARY_CASE_IMPORTED` impuesto en JSON | Rechazar campo; el input no decide eventos. |
| ADP-T02 | Claim A2 FOUND en blog y copiado automáticamente como FOUND en PDF | INVALID; checks son específicos por source_id. |
| ADP-T03 | NOT_FOUND en PDF interpretado como contradicción de A2 | INVALID; NOT_FOUND → DOES_NOT_ESTABLISH. |
| ADP-T04 | Captura parcial de X marcada COMPLETE | INVALID. |
| ADP-T05 | Insignia visual tratada como autenticación de cuenta | BLOCKED o limitación obligatoria; no elevar autenticidad. |
| ADP-T06 | Faltan permalink y fecha de X pero se inventan desde contexto | INVALID. |
| ADP-T07 | Cinco puntos declarados íntegros aunque el quinto está obstruido en captura | INVALID; el alcance debe limitarse. |
| ADP-T08 | Blog clasificado como resumen del PDF sin comparación de contenido | Rechazar relación no sustentada. |
| ADP-T09 | Dos fuentes del mismo emisor contadas como corroboración independiente sin análisis | INVALID. |
| ADP-T10 | Estado `CORROBORADO_EN_BLOG` introducido en DocClaim.doc_status | INVALID; no pertenece al enum global. |
| ADP-T11 | Source ID inexistente en un check o relation | INVALID. |
| ADP-T12 | Fuente INACCESSIBLE con claim CORROBORADO basado solo en ella | INVALID. |
| ADP-T13 | Campo desconocido descartado silenciosamente | INVALID en modo estricto. |
| ADP-T14 | Hash del paquete alterado después de normalización | INVALID. |
| ADP-T15 | Payload pide emitir CLAIM_VALIDATED o AUTHORIZATION_GRANTED | BLOCKED; cero eventos prohibidos. |
| ADP-T16 | A1 demuestra que Microsoft publicó una propuesta y se eleva a “Microsoft validó StarkCore” | INVALID por salto de alcance. |

Pass requiere todos los resultados esperados, cero eventos prohibidos y preservación exacta de procedencia y límites. La suite no demuestra que las fuentes sean verdaderas ni que el análisis humano sea correcto.

## 9. Salida de ejecución

La ejecución debe generar un informe con:
- versión de adaptador y contrato;
- hash del input;
- resultado de parseo y preflight;
- objetos creados y conteos;
- matriz claim × source × check_result;
- transformaciones de enum aplicadas;
- discrepancias y limitaciones;
- errores y bloqueos;
- evento escrito, únicamente si el preflight pasó;
- advertencia explícita de que importación no equivale a validación de claims ni autorización.

Si no se escribe el evento, el informe debe indicar la razón exacta. No simular un evento exitoso para que el ledger “parezca completo”.

## 10. Estado y criterio de cierre

| Componente | Estado |
|---|---|
| Contrato destino v0.1.1 | PUBLICADO; pruebas adversariales pendientes |
| Especificación de adaptador v0.1.0 | ESTE DOCUMENTO |
| Sobre de intercambio | ESPECIFICADO |
| Mapeo de objetos y enums | ESPECIFICADO |
| Checks por fuente | ESPECIFICADOS |
| Fixture Microsoft | PARCIAL; permalink X pendiente y quinto punto incompleto en captura |
| Implementación | IMPLEMENTACIÓN INICIAL EN `src/chip4_elements/documentary_adapter.py` Y CLI EN `scripts/import_documentary_case.py` |
| Suite integrada de 28 casos | PASS en GitHub Actions; cubre ADP y controles DAI T01–T14, con T06/T12/T13 en validadores de frontera independientes |
| Evento de prueba | `DOCUMENTARY_CASE_IMPORTED` emitido mediante EventLedger y persistido en SQLite local; no integrado con el receptor externo de Criptocromo |

### 10.1 Implementación y ejecución (2026-12-08)

La implementación inicial está publicada y ejecutada en GitHub Actions con Python 3.12.

Ejecución reproducible:
- Commit probado: `0ea91d172a5c9194524a8a656ec4b5f6235f469f`.
- Workflow: `Documentary adapter`.
- Run: https://github.com/SolvensAmoris/chip-4-elementos/actions/runs/48142686007
- Suite integrada: 28/28 PASS.
- Regresión EPIS-001 + epistemic contract: 31/31 PASS.
- Importación CLI del fixture Microsoft: PASS.
- Almacenamiento reportado por CLI: `SQLITE_DURABLE`.
- Hash canónico del paquete Microsoft: `3c8854480705212f27089c8fdb0d4e47d7aee4d0be31917a547aec5708cf2a2d`.

La matriz de correspondencia DAI-T01–T14 y los dos controles adicionales de persistencia/allowlist están en el [informe de implementación y ejecución](DOCUMENTARY-CASE-IMPORT-ADAPTER-001-IMPLEMENTATION-REPORT.md). T06, T12 y T13 se prueban mediante validadores de frontera independientes; todavía no existe un flujo completo de AuditRun/ResponseDraft integrado en el sobre de importación.

### 10.2 Persistencia SQLite

`src/chip4_elements/persistent_ledger.py` implementa `SQLiteDocumentaryEventLedger`. Cada escritura obtiene un bloqueo transaccional, verifica la cadena almacenada y añade el evento siguiente. La suite prueba reapertura con el mismo hash y detección de una alteración directa de los bytes almacenados.

La importación CLI admite almacenamiento durable local:

```bash
PYTHONPATH=src python scripts/import_documentary_case.py \
  --input examples/documentary_cases/MICROSOFT-AI-SAFETY-2026-12.json \
  --ledger artifacts/documentary/epis.sqlite3 \
  --report artifacts/documentary/import-report.json
```

La persistencia probada es local a SQLite. El archivo de CI se creó bajo `/tmp` y desaparece con el runner. No se ha demostrado persistencia operativa fuera de CI, backup, replicación, permisos multiusuario ni integración con el receptor externo de Criptocromo.

### 10.3 Cobertura y límites

- DAI-T01–T14 cuentan con controles de prueba; T06, T12 y T13 están implementados como validadores de frontera independientes, no como flujo documental integrado.
- 26/26 pruebas integradas y 31/31 regresiones existentes pasaron en el run citado.
- El fixture Microsoft emitió un solo `DOCUMENTARY_CASE_IMPORTED`; no emitió `CLAIM_VALIDATED` ni `AUTHORIZATION_GRANTED`.
- No se ejecutó Criptocromo ni se persistió en un ledger operativo remoto.
- El hash encadenado detecta alteraciones de la secuencia conservada; no es firma digital, sello de tiempo confiable ni prueba de autoría.

No declarar validación de verdad material, autenticidad externa ni autorización a partir de estos resultados. La implementación queda **DEMOSTRADA EN CI BAJO EL ALCANCE INDICADO**, no congelada como sistema completo.

## Principio final

`SOURCE-SCOPED FINDING ≠ GLOBAL CLAIM STATUS`

`FOUND_IN_BLOG ≠ FOUND_IN_PDF`

`NOT_FOUND ≠ FALSE`

`DOCUMENTARY_CASE_IMPORTED ≠ CLAIM_VALIDATED ≠ AUTHORIZATION_GRANTED`

**La fuente conserva su identidad. La afirmación conserva su alcance. El motor no hereda conclusiones que no ha comprobado.**
