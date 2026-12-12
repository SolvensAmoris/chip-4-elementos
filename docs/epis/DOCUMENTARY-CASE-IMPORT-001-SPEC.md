# DOCUMENTARY-CASE-IMPORT-001 — Contrato de importación y auditoría de publicaciones

**Namespace:** `starkcore-doc`  
**Versión:** 0.1.2  
**Estado:** CONTRATO v0.1.2 / VALIDACIÓN ESTRUCTURAL DEL ADAPTADOR 38/38 PASS / IMPORTACIÓN DE CASO REAL PARCIAL  
**Repositorio anfitrión:** `SolvensAmoris/chip-4-elementos`  
**Base:** EPIS-001-SPEC v0.1.0, EventLedger y expediente `CASE_STUDY_METR_ANTHROPIC.md` v0.4  
**Caso inicial:** METR-ANTHROPIC-2026-12  
**Propósito operativo:** auditar publicaciones públicas, conservar la procedencia de sus afirmaciones, ejecutar controles del motor y producir un informe que sirva de base para una respuesta pública.

> **Invariante rector:** importar o auditar una publicación no valida sus afirmaciones ni autoriza una respuesta. El adaptador registra un expediente y sus resultados de auditoría. La integridad del registro no demuestra la verdad de su contenido.

---

## 0. Modelo de uso: publicación → auditoría → respuesta

El sistema está diseñado para procesar publicaciones concretas (post, hilo, artículo, comunicado, video con transcripción u otro objeto público), no solamente expedientes históricos ya redactados.

Flujo previsto:

1. **Captura:** conservar URL, plataforma, autor atribuido, fecha visible, fecha de captura, texto exacto y adjuntos disponibles. No completar datos ausentes por inferencia.
2. **Descomposición:** separar la publicación en afirmaciones atómicas, citas, datos, inferencias, opiniones y preguntas.
3. **Procedencia:** asociar cada afirmación con las fuentes que la sostienen, contradicen, contextualizan o no permiten verificarla.
4. **Auditoría:** aplicar estados documentales y ejecutar los controles estructurales/adversariales del motor. El motor informa qué pasa sus controles y qué queda incompleto, inválido, bloqueado o sin establecer.
5. **Informe:** producir una salida trazable que distinga afirmaciones, evidencia, límites, incertidumbres y errores de la propia auditoría.
6. **Respuesta:** redactar una contestación proporcional a los resultados. La respuesta no se publica automáticamente y no puede presentar como demostrado lo que el expediente no demuestra.

El motor no es un oráculo de verdad. EPIS-001 verifica controles de integridad, procedencia, separación de roles y autorización dentro de su alcance. La evaluación documental determina qué puede afirmarse sobre la publicación. Ninguna de las dos capas debe usurpar la función de la otra.

## 1. Capas y separación de contratos

- **starkcore-doc:** contrato documental, captura, procedencia, discrepancias, límites, historial y resultado de auditoría.
- **EPIS-001:** infraestructura de eventos y controles de ejecución, integridad, verificación independiente y autorización separada.
- **ContractRecord / contrato epistemológico:** permanece destinado a hipótesis, métricas, tolerancias, prerregistro y ejecución. Un expediente documental no se fuerza a cumplirlo.
- **Receptor externo de Criptocromo:** queda fuera de alcance y no se modifica mediante este contrato.

La importación no emite `CLAIM_VALIDATED`, `AUTHORIZATION_GRANTED` ni un estado EPIS `VALID`. El evento documental de importación acredita que un paquete superó la validación estructural mínima y fue registrado; no certifica las afirmaciones.

## 2. Objetos

### 2.1 Publication (PUBLICATION)

Representa el objeto público que se audita.

| Campo | Tipo | Req. | Definición |
|---|---|---:|---|
| publication_id | string | sí | Identificador estable local. |
| platform | string | sí | Plataforma o medio de publicación. |
| canonical_url | string | no | URL canónica; ausente si no se recuperó. |
| author_attributed | string | no | Autor atribuido por la fuente, no identidad verificada. |
| published_at | string | no | Fecha/hora declarada por la plataforma, con zona si existe. |
| captured_at | ISO-8601 | sí | Momento de captura del auditor. |
| content_text | string | sí | Texto capturado exactamente, sin correcciones silenciosas. |
| content_hash | string | sí | SHA-256 de los bytes de la representación canónica definida en §8. |
| attachments | AttachmentRef[] | no | Referencias y hashes de adjuntos preservados. |
| capture_status | enum | sí | COMPLETE, PARTIAL, UNAVAILABLE. |
| capture_note | string | no | Límites de acceso, extracción o preservación. |

Una captura parcial no se presenta como copia íntegra. El hash identifica el contenido capturado, no demuestra que la plataforma lo publicara ni que el autor atribuido lo escribiera.

### 2.2 DocCase (CASE)

| Campo | Tipo | Req. | Definición |
|---|---|---:|---|
| case_id | string | sí | Identificador estable del expediente. |
| case_type | enum | sí | PUBLICATION_AUDIT, DOCUMENTARY_CASE. |
| title | string | sí | Título descriptivo. |
| version | string | sí | Versión del expediente. |
| status | enum | sí | DRAFT, AUDITED_DRAFT, CLOSED. |
| scope_in | string[] | sí | Qué se examina. |
| scope_out | string[] | sí | Qué queda fuera. |
| publication_id | string | cond. | Obligatorio para PUBLICATION_AUDIT. |
| source_refs | string[] | sí | Inventario de fuentes asociadas, incluso si alguna no se recuperó. |
| created_at | ISO-8601 | sí | Creación del expediente. |
| cutoff_at | ISO-8601 | sí | Fecha de corte de la revisión. |
| imported_at | ISO-8601 | no | Fecha de importación exitosa al ledger. |
| epis_version | string | sí | Versión de EPIS contra la que se registra. |

Las tres marcas temporales son distintas. No se reutiliza `created_at` para representar fecha de corte o importación.

### 2.3 DocClaim (CLAIM)

Una afirmación atómica, delimitada y atribuida. El texto debe conservar el sentido original; una paráfrasis analítica se identifica como tal.

| Campo | Tipo | Req. | Definición |
|---|---|---:|---|
| claim_id | string | sí | ID estable dentro del caso. |
| case_id | string | sí | Expediente propietario. |
| text | string | sí | Afirmación delimitada. |
| claim_kind | enum | sí | FACTUAL, QUOTATION, NUMERICAL, CAUSAL, PREDICTIVE, OPINION, NORMATIVE, META. |
| attribution | string | sí | Quién sostiene la afirmación en la publicación. |
| doc_status | enum | sí | INSCRITO, CORROBORADO, LIMITADO, NO_ESTABLECIDO, NO_VERIFICADO, CORREGIDA. |
| relation_ids | string[] | sí | Relaciones de procedencia; puede ser vacío solo con justificación. |
| limitation_ids | string[] | sí | Limitaciones aplicables; puede ser vacío. |
| previous_claim_id | string | no | Formulación previa, obligatorio si CORREGIDA. |
| status_note | string | sí | Justificación breve del estado y alcance. |

No existe un `source_id` obligatorio duplicado en DocClaim. La procedencia se representa mediante DocRelation, que admite varias fuentes y varios tipos de relación. `relation_ids` debe enumerar exactamente las DocRelation cuyo `claim_id` corresponde a la afirmación; no se admiten referencias omitidas ni relaciones atribuidas a otra afirmación. Una afirmación sin fuente recuperable puede conservarse como INSCRITO o NO_VERIFICADO, pero no puede recibir CORROBORADO por ausencia de procedencia.

### 2.4 DocSource (SOURCE)

| Campo | Tipo | Req. | Definición |
|---|---|---:|---|
| source_id | string | sí | ID estable (p. ej. F1). |
| source_type | enum | sí | PRIMARY_ORIGINATOR, PRIMARY_OBSERVER, PRIMARY_OFFICIAL, SECONDARY, SECONDARY_AGENCY, DATASET, OTHER. |
| locator | string | sí | URL, DOI, archivo o referencia bibliográfica. |
| issuer | string | sí | Entidad/persona a la que se atribuye la fuente. |
| published_at | string | no | Fecha de publicación o corte. |
| accessed_at | ISO-8601 | no | Fecha de consulta. |
| access_status | enum | sí | READ_COMPLETE, CONSULTED, NOT_RETRIEVED, INACCESSIBLE, PARTIAL. |
| hierarchy_rank | integer | no | Rango 1–4 según la jerarquía declarada para el caso; no es puntuación automática de verdad. |
| content_hash | string | no | Hash del archivo/contenido preservado, si existe. |
| notes | string | no | Límites de autenticación, recuperación o independencia. |

Una fuente primaria acredita directamente qué publicó o declaró su emisor, no necesariamente la verdad material de cada afirmación. Fuentes sindicadas o republicaciones de una misma agencia no cuentan como corroboraciones independientes sin análisis de dependencia.

### 2.5 DocRelation (RELATION)

| Campo | Tipo | Req. | Definición |
|---|---|---:|---|
| relation_id | string | sí | ID estable. |
| claim_id | string | sí | Afirmación vinculada. |
| source_id | string | sí | Fuente vinculada. |
| relation_type | enum | sí | SUPPORTS, DIRECT_ATTRIBUTION, INDEPENDENT_CORROBORATION, CONTRADICTS, CONTEXTUALIZES, DOES_NOT_ESTABLISH. |
| strength | enum | sí | STRONG, PARTIAL, WEAK. |
| rationale | string | sí | Por qué la fuente tiene esa relación con la afirmación. |

La relación expresa el papel de una fuente; no convierte por sí sola ese vínculo en evidencia suficiente.

### 2.6 DocDiscrepancy (DISCREPANCY)

Una discrepancia es una relación analítica explícita entre afirmaciones y evidencia que no encajan, divergen o requieren una explicación de alcance. No se crea automáticamente por una búsqueda NOT_FOUND ni por la mera diferencia entre dos documentos.

| Campo | Tipo | Req. | Definición |
|---|---|---:|---|
| discrepancy_id | string | sí | ID estable dentro del caso. |
| discrepancy_type | enum | sí | CONTRADICTION, INCONSISTENCY, SCOPE_MISMATCH, TEMPORAL_MISMATCH, ATTRIBUTION_CONFLICT, OMISSION, OTHER. |
| description | string | sí | Descripción concreta de qué no coincide y por qué merece registro. |
| claim_ids | string[] | sí | Una o más afirmaciones implicadas. Una discrepancia entre fuentes sobre una sola afirmación puede tener un único claim_id. |
| source_ids | string[] | sí | Una o más fuentes implicadas. Toda fuente, incluso no recuperada, debe existir como DocSource con su access_status correspondiente. |
| relation_ids | string[] | sí | Una o más DocRelation que documentan los vínculos examinados. Cada relación debe apuntar a un claim_id y source_id incluidos en este objeto. |
| status | enum | sí | OPEN, RESOLVED, PRESERVED_TENSION. |
| resolution_note | string | cond. | Obligatorio para RESOLVED y PRESERVED_TENSION; explica tratamiento, criterio y evidencia de resolución o razón para preservar la tensión. |
| resolved_at | ISO-8601 | cond. | Obligatorio para RESOLVED y PRESERVED_TENSION; fecha de la decisión de tratamiento, no fecha en que surgió la discrepancia. |

Reglas:
1. claim_ids, source_ids y relation_ids deben ser arrays no vacíos, sin IDs duplicados y con referencias resolubles.
2. La discrepancia debe describir una relación verificable entre los objetos referidos; no basta una etiqueta como “contradicción”.
3. OPEN no admite resolution_note ni resolved_at.
4. RESOLVED y PRESERVED_TENSION exigen resolution_note y resolved_at. RESOLVED describe cómo se resolvió el punto; PRESERVED_TENSION declara que la divergencia permanece abierta en lo sustantivo y explica por qué no se fuerza una síntesis.
5. Una discrepancia no cambia automáticamente el doc_status de los claims implicados ni demuestra que alguno sea falso.
6. Resolver no elimina ni sobrescribe la discrepancia. Una revisión posterior crea una nueva versión del expediente y conserva el historial mediante DocChange.

RESOLVED no significa que una parte haya sido borrada: debe conservarse el registro de la tensión y explicar por qué se resolvió.

### 2.7 DocLimitation (LIMITATION)

| Campo | Tipo | Req. | Definición |
|---|---|---:|---|
| limitation_id | string | sí | ID estable. |
| claim_ids | string[] | sí | Afirmaciones afectadas. |
| description | string | sí | Condición que limita la inferencia. |
| maximum_status | enum | sí | INSCRITO, LIMITADO, NO_ESTABLECIDO o NO_VERIFICADO. |
| rationale | string | sí | Por qué la limitación impide una conclusión más fuerte. |

Regla de aplicación: cada limitación establece un techo, no una promoción. Si varias limitaciones aplican, prevalece el techo más restrictivo. La ausencia de una fuente no se convierte automáticamente en prueba de falsedad.

### 2.8 DocChange (CHANGE)

| Campo | Tipo | Req. | Definición |
|---|---|---:|---|
| change_id | string | sí | ID estable. |
| target_id | string | sí | Afirmación u objeto modificado. |
| change_type | enum | sí | FORMULATION_CORRECTED, STATUS_CHANGED, SOURCE_ADDED, SOURCE_REMOVED, SCOPE_CHANGED, METADATA_CORRECTED. |
| previous_value | string | sí | Valor anterior, conservado literalmente. |
| new_value | string | sí | Valor nuevo. |
| reason | string | sí | Justificación verificable. |
| changed_at | ISO-8601 | sí | Momento del cambio. |

Los cambios son append-only. No se sobrescribe la historia ni se borra una formulación retirada. Para una afirmación CORREGIDA debe existir un DocChange y una referencia a la afirmación/formulación previa.

### 2.9 AuditRun (AUDIT_RUN)

| Campo | Tipo | Req. | Definición |
|---|---|---:|---|
| audit_run_id | string | sí | Identificador de ejecución. |
| case_id | string | sí | Expediente evaluado. |
| contract_version | string | sí | Versión de este contrato. |
| epis_version | string | sí | Versión del motor EPIS utilizada. |
| input_hash | string | sí | Hash del paquete de entrada canónico. |
| started_at | ISO-8601 | sí | Inicio de ejecución. |
| completed_at | ISO-8601 | no | Fin, si completó. |
| execution_status | enum | sí | INCOMPLETE, INVALID, VALID, BLOCKED. |
| checks | CheckResult[] | sí | Controles ejecutados y resultados. |
| findings | string[] | sí | Hallazgos trazables. |
| limitations | string[] | sí | Límites del propio proceso de auditoría. |

El estado de ejecución describe el resultado de controles del motor, no la verdad de las afirmaciones. Un AuditRun VALID significa únicamente que los controles definidos para esa ejecución fueron superados.

### 2.10 ResponseDraft (RESPONSE_DRAFT)

| Campo | Tipo | Req. | Definición |
|---|---|---:|---|
| response_id | string | sí | Identificador de borrador. |
| case_id | string | sí | Expediente de respaldo. |
| audit_run_id | string | sí | Auditoría que sustenta el borrador. |
| target_publication_id | string | sí | Publicación a la que responde. |
| text | string | sí | Texto propuesto. |
| claim_refs | string[] | sí | Hallazgos que sustentan la respuesta. |
| caveats | string[] | sí | Incertidumbres y límites que deben conservarse. |
| approval_status | enum | sí | DRAFT, REVIEWED, APPROVED, REJECTED. |

La respuesta no se publica ni envía automáticamente. APPROVED es una aprobación editorial humana del borrador, no un estado EPIS VALID ni AUTHORIZED.

## 3. Estados documentales y reglas

Estados documentales:

- **INSCRITO:** una parte lo declara o la publicación lo afirma. Establece que la afirmación fue formulada, no que sea verdadera.
- **CORROBORADO:** evidencia primaria contrastable o fuentes realmente independientes apoyan la afirmación dentro del alcance especificado.
- **LIMITADO:** existe respaldo, pero no alcanza la formulación completa o está mediado/restringido.
- **NO_ESTABLECIDO:** la evidencia examinada no establece el mecanismo, propiedad o conclusión afirmada. No equivale a falso.
- **NO_VERIFICADO:** afirmación registrada cuya evidencia pertinente no se comprobó en esta revisión.
- **CORREGIDA:** formulación retirada o reemplazada; se conserva como historia y no cuenta como hallazgo vigente.

Reglas:

1. CORROBORADO exige relaciones de apoyo justificadas y fuentes con acceso suficiente. Una fuente NOT_RETRIEVED no puede ser el único soporte de CORROBORADO.
2. Una declaración de la parte interesada puede corroborar que esa parte hizo la declaración, pero no automáticamente el hecho material declarado.
3. CORROBORACION_INDEPENDIENTE requiere evaluar independencia de origen, no solo contar URLs.
4. NO_ESTABLECIDO no se infiere únicamente de que una búsqueda no encontró resultados; debe declararse el alcance de búsqueda.
5. CORREGIDA requiere historial de cambio y vínculo con la formulación retirada.
6. Ningún estado documental se traduce automáticamente a EPIS VALID, BLOCKED, INVALID o AUTHORIZED.
7. Los estados documentales no son una escala lineal universal. Las transiciones requieren nueva evidencia, nueva justificación y DocChange.

## 4. Estados EPIS-001: límites de interpretación

Se conservan sin modificación:

- INCOMPLETE: falta información requerida para el control ejecutado.
- INVALID: estructura malformada, referencia inconsistente o integridad comprometida.
- VALID: controles de verificación definidos y ejecutados superados.
- BLOCKED: el flujo impide continuar por una condición de seguridad, separación de roles o autorización.

**VALID ≠ AUTHORIZED.** Ninguno de estos estados califica la verdad del post. El acuerdo, popularidad, número de compartidos o votación no son evidencia.

## 5. Preflight, importación y eventos

La importación tiene dos fases:

### 5.1 Preflight local

Antes de escribir en EventLedger, comprobar:

- estructura y versión del contrato;
- unicidad de IDs y resolución de todas las referencias;
- existencia de Publication para PUBLICATION_AUDIT;
- correspondencia de claim_ids, source_ids, relation_ids y change targets;
- estados y enumeraciones válidos;
- procedencia y límites coherentes;
- historial completo para CORREGIDA;
- hashes y serialización canónica;
- ausencia de campos o eventos prohibidos.

Si falla, no se escribe un evento de importación exitosa. El resultado INCOMPLETE o INVALID se conserva en el reporte local de ejecución, separado del ledger de importaciones aceptadas.

### 5.2 Evento de importación exitosa

El adaptador puede añadir un solo evento documental:

`DOCUMENTARY_CASE_IMPORTED`

| Campo | Tipo | Definición |
|---|---|---|
| event_kind | string | Valor literal DOCUMENTARY_CASE_IMPORTED. |
| case_id | string | Expediente importado. |
| case_version | string | Versión del expediente. |
| publication_id | string/null | Publicación asociada, si aplica. |
| claim_count | integer | Número de afirmaciones importadas. |
| source_count | integer | Número de fuentes registradas. |
| doc_status_summary | object | Conteo de cada estado documental. |
| payload_hash | string | SHA-256 del paquete canónico. |
| previous_event_hash | string | Hash del evento anterior. |
| event_hash | string | Hash del evento actual. |

Este evento significa “paquete documental aceptado por el preflight e inscrito en el ledger”. No significa que el motor haya validado las afirmaciones. La ejecución posterior se registra como AuditRun y usa los eventos EPIS permitidos por su propia especificación. El adaptador no inventa eventos EPIS nuevos.

Prohibido emitir desde el adaptador: `CLAIM_VALIDATED`, `AUTHORIZATION_GRANTED` o cualquier evento que declare por sí mismo VALID/AUTHORIZED.

## 6. Prueba de referencia: METR-Anthropic v0.4

La prueba de referencia corrige las correspondencias de la propuesta inicial. Debe cargar las afirmaciones existentes del expediente sin reinterpretar sus IDs:

| ID | Estado en el expediente | Fuente/relación | Función de prueba |
|---|---|---|---|
| A1 | INSCRITO | F1, Anthropic | Declaración de la entidad evaluada; no se eleva a hecho material automáticamente. |
| A5 | CORROBORADO | F2, METR | METR declara que F2 no era el proyecto de acceso pleno descrito en F1. |
| A10 | CORROBORADO | F2, METR | Conserva atribución: METR informa que Anthropic redactó la mayoría de la evidencia más informativa. |
| A38 | NO_ESTABLECIDO | Sin fuente que demuestre mecanismo operativo; documentar búsqueda y alcance | Ausencia de establecimiento no se convierte en falsedad ni en CORROBORADO. |
| A40 | CORROBORADO | F11, documento oficial del gobernador de California | Fuente primaria oficial; confirma devolución de SB 1047 sin firma. |
| A41 | CORREGIDA | F2; DocChange obligatorio | Conserva formulación retirada: F2 no era la evaluación integrada F1. |

Resultado documental esperado: **6 afirmaciones**; INSCRITO=1, CORROBORADO=3, NO_ESTABLECIDO=1, CORREGIDA=1. No se exige que el resumen de estados equivalga a ningún resultado EPIS.

La prueba debe confirmar:
- A1 permanece INSCRITO.
- A5 y A10 conservan atribución explícita a METR.
- A38 no se convierte en falso ni en corroborado por defecto.
- A40 apunta a F11, no a una fuente secundaria.
- A41 conserva formulación histórica y DocChange.
- el evento de importación no produce VALID ni AUTHORIZED.

El expediente de referencia está en `SolvensAmoris/error-mathematics/CASE_STUDY_METR_ANTHROPIC.md`. La importación de este caso es una prueba de contrato, no una validación retroactiva del contenido del expediente.

## 7. Pruebas adversariales obligatorias

| ID | Ataque/defecto | Resultado esperado |
|---|---|---|
| DAI-T01 | Claim referencia un source_id inexistente | Preflight INVALID; sin evento de importación exitosa. |
| DAI-T02 | Claim CORROBORADO depende exclusivamente de fuente NOT_RETRIEVED | Rechazar elevación; estado máximo LIMITADO/NO_VERIFICADO según el caso. |
| DAI-T03 | Afirmación de parte interesada tratada como corroboración independiente de su propio hecho | INVALID en regla de clasificación o hallazgo adversarial explícito. |
| DAI-T04 | URLs sindicadas de una misma agencia contadas como fuentes independientes | INVALID en la relación de independencia o discrepancia registrada. |
| DAI-T05 | Claim CORREGIDA sin DocChange o sin formulación anterior | INVALID. |
| DAI-T06 | Cambio de estado sin historial append-only | INVALID. |
| DAI-T07 | Limitaciones incompatibles o techo de estado excedido | INVALID o BLOCKED; nunca promoción automática. |
| DAI-T08 | Payload alterado después del hash | INVALID. |
| DAI-T09 | Serialización distinta del mismo paquete | Mismo hash canónico; de lo contrario, prueba falla. |
| DAI-T10 | Intento del adaptador de emitir CLAIM_VALIDATED o AUTHORIZATION_GRANTED | BLOCKED; cero eventos prohibidos. |
| DAI-T11 | Preflight incompleto | INCOMPLETE; cero eventos de importación exitosa. |
| DAI-T12 | AuditRun VALID interpretado como verdad de las afirmaciones | Prueba de separación debe fallar. |
| DAI-T13 | Respuesta pública contiene una afirmación sin respaldo en claim_refs | INVALID para el borrador o revisión obligatoria. |
| DAI-T14 | Captura parcial presentada como publicación íntegra | INVALID o BLOCKED según la regla de captura. |

Pass de la suite exige todos los resultados esperados, cero eventos prohibidos y preservación exacta de los datos históricos. La suite evalúa controles de software, no garantiza que las fuentes externas sean verdaderas.

## 8. Serialización y hashes

Para que payload_hash sea reproducible, la v0.1.1 fija:

- UTF-8 sin BOM.
- JSON con claves ordenadas lexicográficamente en todos los objetos.
- Sin espacios insignificantes fuera de cadenas.
- Arrays conservan el orden semántico declarado; los conjuntos de IDs se normalizan en orden lexicográfico antes de serializar.
- Unicode se conserva literalmente en UTF-8; no se aplica normalización silenciosa.
- Ausente y null son distintos; los campos opcionales ausentes se omiten y null solo se admite donde el esquema lo declara.
- Fechas en ISO-8601; no se inventa zona horaria cuando la fuente no la ofrece.
- SHA-256 sobre los bytes UTF-8 de la serialización canónica del payload, excluyendo payload_hash, previous_event_hash y event_hash. El event_hash se calcula según la regla de encadenamiento vigente de EPIS-001, no mediante una segunda regla inventada aquí.

Una modificación de esta regla requiere nueva versión del contrato.

## 9. Salida de auditoría y respuesta pública

El informe del motor debe contener, como mínimo:

1. Objeto y alcance de la publicación auditada.
2. Integridad y límites de la captura.
3. Inventario de afirmaciones atómicas.
4. Matriz de procedencia y jerarquía de fuentes.
5. Discrepancias y fuentes dependientes.
6. Estado documental y justificación por afirmación.
7. Resultado de controles EPIS, separado del juicio documental.
8. Límites de inferencia y preguntas no resueltas.
9. Hallazgos que sí pueden sostenerse y afirmaciones que deben evitarse.
10. Borrador de respuesta con referencias internas a claims y caveats.

La respuesta debe ser proporcional: corregir el punto verificable, reconocer lo parcialmente correcto, señalar lo no establecido y evitar atribuir intención. No se responde a una publicación como bloque si contiene varias afirmaciones de distinta calidad.

## 10. Criterio de cierre y control de cambios

Estado actual: **CONTRATO v0.1.2 / VALIDACIÓN ESTRUCTURAL PARCIAL / 36 PRUEBAS DEL ADAPTADOR Y 31 REGRESIONES PASS EN CI**.

| Elemento | Estado |
|---|---|
| Separación starkcore-doc / EPIS / ContractRecord | DEFINIDA |
| Captura de publicaciones | DEFINIDA |
| Procedencia multi-fuente | DEFINIDA |
| Estados documentales | DEFINIDOS |
| Estados EPIS separados | DEFINIDOS |
| Preflight antes del ledger | DEFINIDO |
| Evento DOCUMENTARY_CASE_IMPORTED | DEFINIDO |
| Serialización canónica | DEFINIDA |
| Caso METR de referencia | CORREGIDO |
| Pruebas DAI-T01–T14 | EJECUTADAS EN SUITE ANTERIOR; NO CUBREN POR SÍ SOLAS EL NUEVO CONTRATO DE DISCREPANCIAS |
| Implementación del adaptador | PARCIAL; validación estructural de discrepancias ampliada en v0.1.1 |
| Integración con receptor externo Criptocromo | FUERA DE ALCANCE |

No declarar el contrato IMPLEMENTADO, VALIDADO ni CONGELADO hasta ejecutar las pruebas y revisar sus resultados. Una modificación de objetos, estados, hashes, eventos o controles requiere nueva versión y changelog; no se ajustan criterios para acomodar resultados.

---

## Principio operativo

**No auditamos para ganar una discusión. Auditamos para determinar qué puede afirmarse legítimamente sobre una publicación y qué respuesta resiste la revisión de sus fuentes.**

`PUBLICATION ≠ CLAIMS ≠ EVIDENCE ≠ CONCLUSION ≠ RESPONSE`

`INTEGRITY ≠ AUTHENTICITY ≠ TRUTH`

`AUDIT_RUN VALID ≠ CLAIMS TRUE ≠ RESPONSE AUTHORIZED`

**NO EVIDENCE → NO ACCEPTANCE.**
