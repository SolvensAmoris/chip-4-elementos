# EPIS-LOCAL-INGESTION-BOUNDARY-001 — Frontera de ingestión local

**Namespace:** `starkcore-epis-local-ingestion`  
**Versión:** 0.1  
**Estado:** DRAFT / DESIGN ONLY / NOT IMPLEMENTED  
**Contrato relacionado:** `EPIS-EVENT-EXCHANGE-001 v0.1.1`  
**Repositorio anfitrión:** `SolvensAmoris/chip-4-elementos`  
**Fecha:** 2026-12-08

> **Invariante rector:** “local” no significa “localhost”. La frontera de confianza se establece mediante identidad del proceso, permisos del sistema operativo y acceso a un archivo de ingreso previamente aprobado. El contenido del archivo no autentica a su productor.

## 1. Propósito

Este documento define un perfil POSIX/Linux de ingestión local para los mensajes JSONL de EPIS-EVENT-EXCHANGE-001 v0.1.1.

El objetivo es impedir que cualquier proceso local pueda introducir mensajes en EPIS simplemente porque comparte la máquina, conoce un puerto o puede escribir en una ruta arbitraria.

Este documento no implementa el receptor, no demuestra que un entorno concreto cumpla los permisos descritos y no modifica el esquema del EventLedger.

## 2. Distinciones de identidad

El receptor debe mantener separadas estas identidades:

| Identidad | Fuente | Qué demuestra | Qué no demuestra |
|---|---|---|---|
| Operador aprobador | Registro de autenticación/auditoría del mecanismo privilegiado de entrega | Qué cuenta local autorizó la instalación del artefacto, si el host conserva esa atribución | Quién creó originalmente el contenido |
| Principal de ingestión | UID/GID efectivo del proceso receptor, obtenido del SO | Bajo qué principal local se ejecuta la operación que escribe EPIS | Qué persona inició la solicitud, salvo que exista un registro externo verificable |
| Proceso receptor | Cuenta de servicio, ejecutable y configuración de despliegue | Bajo qué contexto local se ejecuta la ingestión | Que el binario no fue comprometido |
| Productor declarado | Campos `source.*` del JSON | Qué productor afirma representar el mensaje | Autenticidad del productor |
| Custodio del archivo | UID/GID, permisos y directorio verificados por el SO | Qué principal instaló o controla el artefacto en el límite local | Autoría criptográfica del contenido |

Los campos `source.system`, `source.instance`, `source.repository` y `source.revision` siguen siendo declaraciones no autenticadas. No se convierten en identidad por estar dentro de un archivo local.

## 3. Perfil operativo v0.1

### 3.1 Transporte permitido

El único mecanismo permitido es la lectura de un archivo JSONL previamente aprobado por un operador autorizado y depositado en un directorio de ingreso fijo, configurado fuera del payload.

El receptor:

- no expone HTTP, TCP, UDP, sockets UNIX ni endpoints IPC;
- no escucha en `localhost` ni en interfaces de red;
- no acepta rutas absolutas o relativas proporcionadas por el productor;
- no acepta archivos desde stdin, pipes, FIFOs, dispositivos o sockets;
- no permite que el mensaje seleccione la base SQLite, el directorio de ingreso o el archivo que debe abrirse;
- procesa únicamente un nombre de archivo dentro del directorio fijo y protegido.

La ausencia de endpoint de red debe comprobarse en el despliegue y en las pruebas del proceso; no basta con que la documentación diga que no existe.

### 3.2 Cuenta de servicio

El receptor debe ejecutarse bajo una cuenta de servicio dedicada, por ejemplo `epis-ingest`, sin privilegios administrativos.

Requisitos mínimos:

- no ejecutar como `root`;
- no pertenecer a grupos que permitan modificar el directorio de ingreso;
- no compartir UID con el productor ni con usuarios interactivos;
- no tener permisos de escritura sobre el directorio de ingreso ni sobre los archivos recibidos;
- tener escritura únicamente en los directorios estrictamente necesarios para la base SQLite, sus archivos auxiliares y registros operativos;
- no poder cambiar su UID/GID ni adquirir capacidades privilegiadas;
- no heredar descriptores de archivo ajenos al proceso.

La configuración real de systemd, contenedores, namespaces, SELinux/AppArmor u otro mecanismo de confinamiento debe auditarse por separado. Este contrato no presume que estén configurados.

### 3.3 Directorio de ingreso

El directorio debe estar fijado en configuración local protegida. Perfil de referencia:

- propietario: `root`;
- grupo: `epis-ingest`;
- modo: `0750`;
- no escribible por grupo ni otros; únicamente el propietario privilegiado instala, reemplaza o elimina entradas;
- el grupo `epis-ingest` dispone de lectura y travesía, no de escritura;
- no sustituible ni renombrable por el usuario del receptor;
- ubicado en un sistema de archivos local administrado por el host.

El receptor abre el directorio una sola vez al iniciar, conserva su descriptor y realiza aperturas relativas a ese descriptor. No debe resolver rutas suministradas por el mensaje.

El perfil `root:epis-ingest 0750` es intencional: `root` controla la instalación de archivos y el servicio solo puede recorrer y leer. No se concede escritura al grupo del servicio. Un directorio `0700` propiedad de `epis-ingest` no es equivalente, porque permitiría al propio receptor crear, sustituir o eliminar entradas. La entrega humana o automatizada debe pasar por un mecanismo privilegiado separado, que instala el archivo aprobado. No se habilita escritura directa al directorio para usuarios interactivos ni se usa un grupo compartido con permiso de escritura.

Si el directorio, su propietario o sus permisos no coinciden con el perfil configurado, el receptor no inicia la ingestión.

### 3.4 Archivo aprobado

El archivo debe ser instalado por un mecanismo privilegiado de entrega, separado del proceso receptor, en el directorio protegido. La identidad del operador humano solo se atribuye si ese mecanismo registra de forma verificable la cuenta que solicitó y autorizó la entrega. El UID propietario del archivo, por sí solo, identifica al custodio/instalador del artefacto según el sistema de archivos, no necesariamente a la persona que lo creó ni a quien aprobó su contenido. Perfil de referencia:

- tipo: archivo regular;
- propietario: `root`;
- grupo: `epis-ingest`;
- modo: `0440`;
- enlace duro: exactamente uno (`st_nlink == 1`);
- tamaño máximo fijado en configuración;
- nombre limitado a un identificador permitido, sin separadores de ruta.

El modo `0400` solo sería adecuado si el UID propietario fuese precisamente el UID lector previsto. No debe copiarse como receta universal. El perfil `root:epis-ingest 0440` permite lectura por el servicio sin concederle propiedad ni escritura.

El receptor debe rechazar:

- symlinks;
- hardlinks adicionales;
- directorios;
- FIFO, sockets y dispositivos;
- archivos escribibles por grupo u otros;
- propietario o grupo inesperados;
- archivos fuera del directorio fijado;
- nombres con `..`, separadores, bytes NUL o componentes de ruta;
- archivos que excedan los límites de tamaño o líneas.

### 3.5 Apertura segura

En Linux, el receptor debe abrir el archivo relativo al descriptor del directorio protegido, usando como mínimo semántica equivalente a:

- `openat(dirfd, basename, O_RDONLY | O_CLOEXEC | O_NOFOLLOW | O_NONBLOCK)`;
- validar con `fstat(fd)` que el descriptor corresponde a un archivo regular;
- verificar UID, GID, modo, número de enlaces y tamaño sobre el descriptor ya abierto;
- leer desde ese descriptor, no reabrir la ruta;
- aplicar un límite duro de bytes durante la lectura, incluso si el tamaño inicial parecía válido.

Cuando esté disponible, se prefiere `openat2` con restricciones equivalentes a `RESOLVE_BENEATH | RESOLVE_NO_SYMLINKS | RESOLVE_NO_MAGICLINKS`. La implementación debe documentar el fallback utilizado y probarlo. Una comprobación previa de ruta seguida de una apertura normal no basta, porque deja una ventana TOCTOU.

El descriptor abierto fija el objeto que se está leyendo; no elimina la necesidad de proteger el directorio ni sustituye la comprobación de permisos.

## 4. Aprobación y transferencia del archivo

El flujo de entrega es:

1. El productor genera un artefacto JSONL fuera del directorio protegido.
2. Un operador o proceso de despliegue autorizado revisa el nombre, tamaño y procedencia declarada.
3. El artefacto se copia a un archivo temporal dentro del directorio protegido.
4. Se valida que la copia esté completa y que el formato sea legible.
5. El artefacto se instala con propietario, grupo y permisos del perfil aprobado.
6. Se publica mediante renombrado atómico dentro del mismo sistema de archivos.
7. El receptor abre el nombre aprobado y procesa el descriptor.
8. El resultado de importación se registra de acuerdo con EPIS-EVENT-EXCHANGE-001.

El renombrado atómico evita que el receptor observe una copia parcialmente escrita, pero no autentica al productor ni convierte el contenido en verdadero.

La aprobación del operador es una decisión local explícita. No debe inferirse de que el archivo exista, tenga un hash válido o declare un repositorio conocido.

## 5. Asignación de actor y rol

En este perfil, el proceso receptor se ejecuta como la cuenta dedicada `epis-ingest`. Por tanto, el principal que firma la operación EPIS es el principal de servicio, no una persona inferida a partir del nombre del archivo o de `source.*`.

- `actor_id` se asigna al principal local `epis-ingest` mediante configuración protegida.
- `role` se asigna mediante una tabla local de permisos mínimos; no se concede `Auditor`.
- Los campos de actor, rol, permisos y autorización en el JSON se rechazan.
- `source.*` se conserva únicamente como procedencia declarada.
- La cuenta que aprobó e instaló el archivo puede registrarse como `operator_id` en un registro operativo separado, únicamente si el mecanismo privilegiado de entrega conserva una atribución autenticada. No se copia ese dato a `actor_id` por inferencia.

Si el UID/GID efectivo del receptor no coincide con la cuenta de servicio configurada, o el principal de servicio no tiene permiso explícito para importar, el resultado es `REJECTED` y no hay append en EventLedger.

El UID del proceso identifica una cuenta local, no necesariamente a una persona física. La atribución personal del operador requiere controles adicionales del sistema de autenticación y auditoría del host.

## 6. Límites de confianza y amenazas no cubiertas

Este perfil protege contra procesos locales sin permisos para modificar el directorio de ingreso, reemplazar archivos aprobados o escribir en el EventLedger.

No protege por sí solo contra:

- `root` comprometido o administrador malicioso;
- compromiso del kernel o del sistema de archivos;
- proceso malicioso ejecutándose con el mismo UID/GID privilegiado;
- operador autorizado que instala deliberadamente un archivo falso;
- alteración del productor antes de que el operador apruebe el artefacto;
- robo de credenciales del operador;
- compromiso del binario o de sus dependencias;
- manipulación física o de almacenamiento fuera del modelo del host.

La autenticidad criptográfica del productor requiere un contrato separado: firma digital del mensaje o manifiesto, clave de productor previamente vinculada a una identidad y verificación explícita en el receptor. No se presume implementada en este perfil.

## 7. Fallo seguro

Cualquier incumplimiento de la frontera del SO debe detener la ingestión antes de parsear o persistir el evento.

No se permite:

- degradar a HTTP o localhost si falla la lectura del archivo;
- aceptar rutas alternativas proporcionadas por el productor;
- cambiar permisos automáticamente para “hacer funcionar” la importación;
- seguir con identidad desconocida;
- inferir actor o rol desde `source.*`;
- mover el archivo a una ruta no protegida como fallback;
- escribir el rechazo en EventLedger.

El rechazo operativo puede registrarse en el registro de seguridad separado, con metadatos mínimos y límites propios. El registro no debe almacenar cuerpos ilimitados ni afectar la disponibilidad del EventLedger.

## 8. Pruebas de conformidad

| ID | Prueba | Resultado esperado |
|---|---|---|
| LIB-T01 | Archivo regular aprobado, propietario y modo esperados | Puede continuar a validación JSONL |
| LIB-T02 | Archivo symlink | Rechazo antes de parsear |
| LIB-T03 | FIFO, socket o dispositivo | Rechazo antes de leer |
| LIB-T04 | Archivo fuera del directorio fijo | No se puede seleccionar; rechazo |
| LIB-T05 | Ruta con `..` o separador | Rechazo |
| LIB-T06 | Archivo modificable por grupo u otros | Rechazo |
| LIB-T07 | UID/GID propietario inesperado | Rechazo |
| LIB-T08 | Directorio padre escribible por usuario no confiable | Receptor no inicia |
| LIB-T09 | Hardlink con `st_nlink > 1` | Rechazo |
| LIB-T10 | Archivo mayor al límite configurado | Rechazo sin lectura ilimitada |
| LIB-T11 | Sustitución de ruta después de abrir | El receptor procesa solo el descriptor ya abierto; no reabre la ruta |
| LIB-T12 | Archivo reemplazado entre comprobación de ruta y apertura | No hay comprobación separada vulnerable; apertura relativa segura |
| LIB-T13 | Proceso receptor ejecutado como root | Rechazo de configuración o fallo del preflight |
| LIB-T14 | Productor intenta suministrar actor o rol | Rechazo de esquema; cero append |
| LIB-T15 | UID local sin permiso de importación | `REJECTED`; cero append |
| LIB-T16 | source.system falsificado dentro de archivo válido | Se conserva como declaración; no se trata como identidad autenticada |
| LIB-T17 | Intento de conexión a endpoint de red del receptor | No existe endpoint habilitado |
| LIB-T18 | Error al verificar propietario/permisos | Fallo cerrado; cero append |
| LIB-T19 | Archivo cambiado durante la transferencia temporal | El artefacto no se publica como aprobado |
| LIB-T20 | Archivo aprobado por operador, pero contenido semánticamente inválido | Rechazo por EPIS-EVENT-EXCHANGE; cero append |
| LIB-T21 | Ataque TOCTOU: sustituir la entrada por symlink durante la apertura | La apertura relativa con `O_NOFOLLOW` y validación `fstat(fd)` rechaza el symlink; nunca se abre el destino |
| LIB-T22 | Archivo con `st_nlink > 1` | Rechazo antes de parsear; cero append |
| LIB-T23 | Archivo cuyo UID/GID no pertenece al perfil de instalación permitido | Rechazo; `operator_id` no se infiere del propietario y queda `UNKNOWN` si no existe auditoría autenticada de la entrega |
| LIB-T24 | Directorio de ingreso con propietario, grupo o bits de permiso distintos de `root:epis-ingest 0750` | Receptor no inicia; no se corrigen permisos automáticamente |

Cada prueba debe registrar plataforma, UID/GID efectivo, permisos observados, syscall o mecanismo usado y resultado. Las pruebas unitarias simuladas no sustituyen pruebas de integración bajo cuentas y permisos reales.

## 9. Criterios de aceptación

- [ ] Directorio de ingreso fijo y protegido por el SO.
- [ ] Cuenta de servicio dedicada y sin privilegios administrativos.
- [ ] No hay socket, HTTP, localhost ni endpoint de red.
- [ ] El receptor no acepta rutas arbitrarias ni stdin.
- [ ] Apertura relativa a descriptor de directorio, sin symlinks.
- [ ] Validación de tipo, UID/GID, modo, hardlinks y tamaño sobre descriptor abierto.
- [ ] Archivo instalado mediante handoff privilegiado y publicación atómica.
- [ ] Actor y rol derivados del contexto local, nunca del payload.
- [ ] Procedencia del productor permanece declarativa.
- [ ] Pruebas LIB-T01–T24 ejecutadas en un host representativo.
- [ ] UID/GID del archivo se trata como identidad de custodio/instalador, no como prueba automática de identidad humana del operador.
- [ ] El directorio de ingreso no es escribible por `epis-ingest`, usuarios interactivos ni grupos compartidos.
- [ ] Auditoría de configuración de servicio y permisos del sistema operativo.
- [ ] Revisión adversarial independiente.

## 10. Estado y limitaciones

Este documento es una especificación de frontera local, no una implementación. No se han ejecutado pruebas de permisos, syscalls, aislamiento, configuración systemd, SELinux/AppArmor ni integración con SQLite. No se afirma que el repositorio o el entorno actual satisfagan el perfil.

La versión 0.1 está deliberadamente limitada a POSIX/Linux. Otros sistemas operativos requieren un perfil equivalente con controles nativos demostrables, no una traducción nominal de los bits POSIX.

**Estado final:** diseño propuesto v0.1.1; implementación, pruebas de host y verificación de despliegue pendientes. Esta revisión aclara la separación entre entrega privilegiada e ingestión y amplía la matriz con LIB-T21–T24; no afirma que las pruebas se hayan ejecutado.
