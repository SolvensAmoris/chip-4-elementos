# EPIS-EVENT-EXCHANGE-001 — Contrato neutral de intercambio de eventos

**Namespace:** `starkcore-epis-exchange`  
**Versión:** 0.1.0  
**Estado:** DRAFT / SPECIFICATION ONLY / NOT IMPLEMENTED  
**Repositorio anfitrión:** `SolvensAmoris/chip-4-elementos`  
**Sistemas previstos:** Criptocromo (TypeScript) ↔ EPIS EventLedger (Python/SQLite)  
**Fecha:** 2026-12-08

> **Invariante rector:** transportar un evento no valida su contenido, no acredita la identidad de quien lo originó y no concede autoridad. El receptor conserva la decisión de aceptación y la asignación de actor/rol.

## 1. Propósito y alcance

Este contrato define un formato JSONL interoperable y reglas mínimas para transportar eventos documentales desde un productor externo hacia el ledger EPIS persistente.

La versión 0.1 se limita a la importación documental mediante el único tipo permitido:

`DOCUMENTARY_CASE_IMPORTED`

No define replicación bidireccional, sincronización de estado, autorización, validación científica, firma digital, sellado de tiempo confiable ni transporte autenticado. No modifica el contrato documental ni el esquema del EventLedger existente.

## 2. Fronteras semánticas

Se mantienen separadas estas operaciones:

- **SERIALIZE:** representar un mensaje como JSON.
- **TRANSPORT:** entregar una línea JSONL al receptor.
- **VERIFY_INTEGRITY:** comprobar esquema, digest y consistencia de bytes.
- **DEDUPLICATE:** reconocer un reintento del mismo mensaje.
- **ACCEPT_AND_APPEND:** registrar un evento permitido en el ledger.
- **VALIDATE_CLAIM / AUTHORIZE:** operaciones fuera de este contrato.

Un resultado positivo en una etapa no implica las siguientes. En particular:

`TRANSPORTED ≠ INTEGRITY_VERIFIED ≠ ACCEPTED ≠ CLAIM_VALIDATED ≠ AUTHORIZED`

## 3. Sobre JSONL v0.1

Un archivo o flujo contiene un objeto JSON por línea. Cada línea es un mensaje independiente UTF-8. Se rechazan líneas vacías, JSON concatenado, BOM, campos duplicados detectables por el parser, valores no finitos y objetos raíz que no sean JSON objects.

Esquema lógico:

```json
{
  "exchange_schema": "EPIS-EVENT-EXCHANGE-001",
  "exchange_version": "0.1.0",
  "message_id": "urn:uuid:00000000-0000-4000-8000-000000000001",
  "idempotency_key": "criptocromo:instance-01:00000000-0000-4000-8000-000000000001",
  "source": {
    "system": "criptocromo",
    "instance": "instance-01",
    "repository": "SolvensAmoris/criptocromo",
    "revision": "FULL_40_CHAR_GIT_SHA"
  },
  "emitted_at": "2026-12-08T19:00:00Z",
  "event": {
    "kind": "DOCUMENTARY_CASE_IMPORTED",
    "case_id": "CASE-EXAMPLE-001",
    "case_version": "0.1",
    "publication_id": null,
    "claim_count": 0,
    "source_count": 0,
    "doc_status_summary": {},
    "payload_hash": "64_LOWERCASE_HEX"
  },
  "payload_sha256": "64_LOWERCASE_HEX",
  "message_sha256": "64_LOWERCASE_HEX"
}
```

El ejemplo es ilustrativo, no un fixture válido para importar: los valores placeholder deben sustituirse por valores reales y los hashes recalcularse.

### 3.1 Campos requeridos

| Campo | Regla |
|---|---|
| exchange_schema | Literal exacto `EPIS-EVENT-EXCHANGE-001`. |
| exchange_version | Literal exacto `0.1.0`; no se permite negociación implícita. |
| message_id | Identificador global del mensaje, estable en todos los reintentos. |
| idempotency_key | Clave estable para deduplicación; no cambia en un reintento. |
| source.system | Identificador declarado del productor. |
| source.instance | Identificador declarado de la instancia productora. |
| source.repository | Repositorio de origen declarado. |
| source.revision | SHA Git completo de 40 caracteres hexadecimales minúsculos. |
| emitted_at | Fecha ISO-8601 UTC con sufijo `Z`. Es declarativa, no un sello confiable. |
| event | Objeto de evento sujeto a allowlist y validación semántica. |
| payload_sha256 | SHA-256 de los bytes canónicos UTF-8 de `event`. |
| message_sha256 | SHA-256 del objeto completo sin este campo, serializado canónicamente. |

Los campos adicionales se rechazan en v0.1. Los campos opcionales futuros requieren nueva versión del contrato, no extensiones silenciosas.

Los conjuntos de claves son cerrados también en los objetos anidados: `source` admite únicamente `system`, `instance`, `repository` y `revision`; `event` admite únicamente los campos enumerados en §3.2. No se aceptan propiedades extra dentro de esos objetos.

### 3.2 Evento permitido

`event.kind` debe ser exactamente `DOCUMENTARY_CASE_IMPORTED`.

Campos obligatorios del evento:

- `case_id`: texto no vacío.
- `case_version`: texto no vacío.
- `publication_id`: texto no vacío o null.
- `claim_count`: entero no negativo; booleanos no cuentan como enteros.
- `source_count`: entero no negativo.
- `doc_status_summary`: objeto de conteos por estado documental permitido; cada valor es entero no negativo.
- `payload_hash`: SHA-256 hexadecimal minúsculo del paquete documental canónico.

El receptor recalcula los hashes. No confía en los valores declarados por el productor.

Las únicas claves admitidas en `doc_status_summary` son `INSCRITO`, `CORROBORADO`, `LIMITADO`, `NO_ESTABLECIDO`, `NO_VERIFICADO` y `CORREGIDA`. Las seis deben estar presentes, incluso con valor cero. La suma de sus conteos debe ser igual a `claim_count`.

## 4. Canonicalización y hashes

Para v0.1, la canonicalización es equivalente a:

- claves de objetos ordenadas lexicográficamente;
- separadores compactos `,` y `:`;
- UTF-8;
- Unicode sin escape forzado;
- rechazo de NaN e Infinity;
- sin espacios externos ni salto de línea en los bytes hasheados.

`payload_sha256 = SHA256(canonical_utf8(event))`

`message_sha256 = SHA256(canonical_utf8(message_without_message_sha256))`

El salto de línea delimitador de JSONL no forma parte del hash. El hash no autentica al emisor, no prueba cuándo se creó el mensaje ni demuestra la verdad del evento.

**Restricción de interoperabilidad:** los productores TypeScript deben evitar números fuera del rango entero seguro de JavaScript y no deben depender de normalizaciones Unicode implícitas. Los campos de conteo son enteros seguros. Los identificadores y hashes son strings.

## 5. Idempotencia y conflicto

La deduplicación es obligatoria y persistente.

| Condición | Resultado |
|---|---|
| Clave nueva + hashes válidos + evento permitido | `ACCEPTED`; append único. |
| Misma `idempotency_key` + mismo `message_sha256` | `DUPLICATE_NOOP`; no insertar otro evento. |
| Misma `idempotency_key` + distinto `message_sha256` | `CONFLICT_BLOCKED`; no mutar ledger. |
| Mismo `message_id` con contenido distinto | `CONFLICT_BLOCKED`. |
| Mismo `message_id` y mismo contenido, distinta clave | `CONFLICT_BLOCKED`; no permitir alias para el mismo mensaje. |
| Evento o versión no permitidos | `REJECTED`; no mutar ledger. |

La tabla de recibos debe imponer restricciones UNIQUE sobre `idempotency_key` y `message_id`. La comparación y el append deben ocurrir dentro de una única transacción SQLite, protegida contra concurrencia. Un proceso que muere antes del commit no debe dejar un recibo sin evento ni un evento sin recibo.

La retención de recibos debe ser al menos tan larga como la retención de eventos. No se permite borrar recibos para forzar una reimportación.

## 6. Identidad, confianza y asignación de roles

Los campos `source.*`, `message_id`, `emitted_at` y cualquier identidad declarada son datos proporcionados por el productor. En v0.1 no constituyen autenticación criptográfica.

El receptor:
1. valida el origen declarado contra una configuración local de productores permitidos;
2. asigna localmente `actor_id` y `role` mediante una tabla de confianza/configuración del receptor;
3. no acepta `actor_id`, `role`, permisos o decisiones de autorización enviados por el productor;
4. registra la procedencia declarada dentro del payload de auditoría, sin elevarla a identidad verificada.

Si no existe una asociación local explícita para el productor, el resultado es `REJECTED`. La revisión Git declarada no demuestra por sí sola que el productor ejecutó ese código.

## 7. Mapeo al EventLedger

El receptor solo puede añadir:

`kind = DOCUMENTARY_CASE_IMPORTED`

El EventLedger conserva su envoltura propia:

- `sequence`
- `actor_id` (asignado por el receptor)
- `role` (asignado por el receptor)
- `kind`
- `payload`
- `previous_hash`
- `event_hash`

El payload persistido debe incluir como mínimo:
- los campos del evento documental validados;
- `exchange_schema` y `exchange_version`;
- `message_id` e `idempotency_key`;
- `message_sha256` y `payload_sha256`;
- `source` y `emitted_at` declarados;
- resultado de verificación del receptor y timestamp local de recepción, claramente etiquetado como reloj local no confiable.

El hash de cadena del EventLedger se calcula con el algoritmo propio de EPIS sobre la envoltura completa del evento. No se reutiliza `message_sha256` como `event_hash`.

## 8. Estados de recepción

Estados de respuesta del receptor (no son estados EPIS ni estados documentales):

- `ACCEPTED`: validación de transporte superada y evento añadido de forma duradera.
- `DUPLICATE_NOOP`: mensaje idéntico ya registrado; no hubo nueva mutación.
- `REJECTED`: esquema, versión, origen o tipo no permitido.
- `INTEGRITY_FAILED`: digest o canonicalización no coincide.
- `CONFLICT_BLOCKED`: colisión de identidad/idempotencia con contenido diferente.
- `STORAGE_FAILED`: no se pudo confirmar la transacción; el productor puede reintentar con la misma clave.

Un `ACCEPTED` acredita únicamente que el receptor aceptó y persistió un evento documental permitido. No valida afirmaciones ni concede permisos.

## 9. Fallo seguro

- Cualquier error de parseo, validación, hash, identidad o persistencia termina sin append.
- No se corrigen campos automáticamente.
- No se inventan IDs, fechas, fuentes ni roles.
- No se degrada silenciosamente a otra versión.
- No se reintenta con una clave nueva cuando el resultado anterior es incierto; se reintenta con la misma clave y se consulta la deduplicación.
- No se modifica un evento ya persistido para “arreglarlo”; una corrección futura requiere un nuevo evento permitido por un contrato posterior.

## 10. Eventos y acciones prohibidos

Este contrato no permite importar ni generar:
- `CLAIM_VALIDATED`
- `AUTHORIZATION_GRANTED`
- `VALID` o `AUTHORIZED` como conclusión global derivada de transporte
- cambios de estado científico o editorial;
- ejecución de workflows, publicación, despliegue o acciones externas.

La allowlist es cerrada. Un evento desconocido se rechaza, aunque su estructura sea válida.

## 11. Pruebas de conformidad obligatorias

| ID | Prueba | Resultado esperado |
|---|---|---|
| EEX-T01 | Mensaje válido nuevo | Un append y un recibo atómicos. |
| EEX-T02 | Repetición exacta | `DUPLICATE_NOOP`; secuencia sin cambios. |
| EEX-T03 | Misma clave, payload alterado | `CONFLICT_BLOCKED`; ledger intacto. |
| EEX-T04 | Mismo message_id, otra clave | `CONFLICT_BLOCKED`. |
| EEX-T05 | Hash de payload incorrecto | `INTEGRITY_FAILED`; cero append. |
| EEX-T06 | Hash de mensaje incorrecto | `INTEGRITY_FAILED`; cero append. |
| EEX-T07 | Tipo `CLAIM_VALIDATED` | `REJECTED`; cero append. |
| EEX-T08 | Tipo `AUTHORIZATION_GRANTED` | `REJECTED`; cero append. |
| EEX-T09 | Productor no configurado | `REJECTED`; cero append. |
| EEX-T10 | Productor intenta fijar actor/rol | Campo extra rechazado; cero append. |
| EEX-T11 | Dos importaciones concurrentes idénticas | Un solo append; otra respuesta duplicada. |
| EEX-T12 | Dos importaciones concurrentes conflictivas | Un append máximo; conflicto explícito. |
| EEX-T13 | Interrupción antes del commit | Sin recibo huérfano ni evento parcial. |
| EEX-T14 | Reinicio y reintento | Deduplicación preservada tras reabrir SQLite. |
| EEX-T15 | Alteración manual de la cadena | Verificación del ledger falla cerrado. |
| EEX-T16 | Número fuera de rango seguro / NaN / Infinity | Rechazo antes del append. |
| EEX-T17 | JSONL con línea truncada o vacía | Rechazo de esa línea; sin reparación silenciosa. |
| EEX-T18 | Versión desconocida o campo extra | Rechazo; no negociación implícita. |

## 12. Dependencias de implementación

La implementación deberá ampliar el backend SQLite con una operación transaccional que coordine:
1. validación de la cadena existente;
2. consulta/registro de `message_id` e `idempotency_key`;
3. append del evento EPIS;
4. inserción del recibo;
5. commit único.

No es suficiente llamar secuencialmente al método `append()` actual y después insertar un recibo en otra transacción: eso permite estados parciales.

La implementación debe mantener el ledger documental restringido a `DOCUMENTARY_CASE_IMPORTED`. El receptor de Criptocromo será un productor de mensajes, nunca una autoridad de EPIS.

## 13. Criterios de aceptación de la especificación

- [ ] Sobre JSONL y canonicalización definidos sin ambigüedad.
- [ ] Idempotencia persistente y conflicto definidos.
- [ ] Asignación de actor/rol reservada al receptor.
- [ ] Append y recibo requieren atomicidad SQLite.
- [ ] Allowlist cerrada a `DOCUMENTARY_CASE_IMPORTED`.
- [ ] Eventos de validación y autorización expresamente prohibidos.
- [ ] Pruebas EEX-T01–T18 definidas.
- [ ] Revisión adversarial y fixtures interoperables Python/TypeScript pendientes.

## 14. Limitaciones conocidas

Esta especificación no demuestra interoperabilidad ejecutable. No hay todavía productor TypeScript, receptor implementado, fixtures compartidos, pruebas de concurrencia ni pruebas de recuperación. No hay autenticación criptográfica del productor, firma digital, trusted timestamp, replicación remota ni control de acceso multiusuario demostrado.

**Estado final:** contrato propuesto v0.1.0; implementación y conformidad pendientes.
