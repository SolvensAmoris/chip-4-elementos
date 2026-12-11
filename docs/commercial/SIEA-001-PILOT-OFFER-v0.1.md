# SIEA-001 — Oferta piloto de auditoría independiente de evidencia

**Versión:** 0.1  
**Estado:** PROPUESTA COMERCIAL PARA VALIDACIÓN; NO ES UN SERVICIO CERTIFICADO  
**Responsable:** Solvens Amoris  
**Base técnica:** `chip-4-elementos`, adaptador DOCUMENTARY-CASE-IMPORT-ADAPTER-001 v0.1.0

## 1. Propuesta

Revisión independiente de afirmaciones técnicas o institucionales contenidas en una publicación, informe, comunicado, página de producto o documento público.

El servicio identifica qué afirma el material, qué fuentes respaldan o contradicen cada afirmación, qué puede establecerse con la evidencia consultada y cuáles son los límites de la revisión.

**Promesa comercial:** entregar un mapa trazable de afirmaciones, fuentes, discrepancias y límites. No prometer certificar la verdad, autenticar identidades sin medios suficientes ni garantizar cumplimiento normativo.

## 2. Cliente inicial

- Empresas pequeñas de software o IA que publican capacidades, resultados o declaraciones técnicas.
- Consultores y agencias que preparan informes o propuestas tecnológicas.
- Grupos de investigación o innovación que necesitan revisar la trazabilidad de un informe antes de publicarlo.

La primera cohorte se limita a materiales públicos. No recibir expedientes confidenciales, datos personales sensibles, secretos comerciales ni credenciales durante el piloto.

## 3. Alcance cerrado del piloto

Una pieza documental de hasta 10 afirmaciones y 8 fuentes identificadas por el cliente o localizadas durante la revisión, con un máximo de 5 días hábiles desde la recepción completa.

Incluye:

1. Delimitación del objeto, fecha de corte y preguntas de revisión.
2. Descomposición de afirmaciones atómicas.
3. Matriz afirmación × fuente × relación.
4. Clasificación documental: INSCRITO, CORROBORADO, LIMITADO, NO_ESTABLECIDO, NO_VERIFICADO o CORREGIDA.
5. Registro de discrepancias y limitaciones.
6. Informe final en PDF o Markdown y reunión de devolución de hasta 45 minutos.
7. Una ronda de correcciones por errores factuales del propio informe.

No incluye auditoría de ciberseguridad, pentest, dictamen legal, certificación, auditoría financiera, peritaje, autenticación forense de cuentas ni evaluación exhaustiva de un sistema de IA.

## 4. Precio de validación

**Precio piloto propuesto: MXN $4,500.**

Es un precio experimental para los primeros dos clientes, no una tarifa de mercado demostrada. Se propone 50% al iniciar y 50% contra entrega. Cualquier ampliación de alcance requiere cotización separada.

Antes de aceptar pagos se confirmarán las obligaciones fiscales, el mecanismo de contratación y, si corresponde, la emisión de CFDI como persona física. No se requiere constituir una sociedad para validar la demanda, pero sí operar conforme a las obligaciones aplicables.

## 5. Método y controles

El método separa:

- Afirmación ≠ Evidencia.
- Integridad del registro ≠ verdad del contenido.
- Autenticidad ≠ verdad.
- VALID ≠ AUTHORIZED.
- NOT_FOUND ≠ FALSE.

Cada conclusión conserva atribución, fuente, alcance y limitación. Los resultados negativos y la falta de acceso se registran; no se rellenan por inferencia.

## 6. Base técnica existente y límites demostrados

El repositorio anfitrión contiene el contrato documental DOCUMENTARY-CASE-IMPORT-001 v0.1.1 y el adaptador DOCUMENTARY-CASE-IMPORT-ADAPTER-001 v0.1.0.

El informe de implementación registra 28/28 pruebas integradas PASS, 31/31 pruebas de regresión EPIS/epistemic contract PASS y una importación CLI del fixture Microsoft PASS. También documenta límites importantes: el flujo completo AuditRun/ResponseDraft no está integrado; SQLite se probó localmente en CI; no hay persistencia operativa externa, backup, replicación, permisos multiusuario ni integración con el receptor remoto de Criptocromo.

Por tanto, la oferta inicial es una **auditoría asistida por herramientas y revisión humana**, no un SaaS autónomo. La ejecución demostrada en CI no equivale a validación de verdad material ni a certificación del servicio.

Referencias:
- [Contrato documental](../epis/DOCUMENTARY-CASE-IMPORT-001-SPEC.md)
- [Especificación del adaptador](../epis/DOCUMENTARY-CASE-IMPORT-ADAPTER-001-SPEC.md)
- [Informe de implementación y ejecución](../epis/DOCUMENTARY-CASE-IMPORT-ADAPTER-001-IMPLEMENTATION-REPORT.md)

## 7. Política de datos para el piloto

- Trabajar únicamente con materiales públicos y datos de prueba.
- No cargar documentos de clientes en AWS durante esta fase.
- No solicitar contraseñas, tokens, credenciales ni datos personales sensibles.
- Conservar una copia de trabajo solo durante el periodo acordado y documentar su eliminación.
- No publicar el nombre del cliente, el informe ni sus resultados sin autorización escrita.

AWS se utilizará inicialmente para alojar una página de presentación o una demo con datos sintéticos, después de revisar presupuesto, políticas de organización y costos. No es necesario consumir créditos para ejecutar el primer piloto manual.

## 8. Criterio de validación comercial

La oferta se considera validada solo si se obtiene:

- 10 conversaciones con prospectos del perfil definido;
- al menos 3 solicitudes concretas de propuesta;
- al menos 1 piloto pagado.

Interés verbal, visitas a la página o pruebas internas no cuentan como venta.

Si no aparece un piloto pagado tras 10 conversaciones cualificadas, revisar problema, segmento y lenguaje comercial antes de construir infraestructura adicional.

## 9. Siguiente paso

Preparar una muestra demostrativa con un documento público, usando datos y fuentes reproducibles, y redactar una página de presentación de una sola pantalla. La muestra debe marcar claramente qué fue ejecutado, qué fue revisado manualmente y qué no está demostrado.
