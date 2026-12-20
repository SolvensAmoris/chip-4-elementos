# Nota sobre `audit/COMPONENTS.md`

El archivo `audit/COMPONENTS.md` solicitado para esta revisión **no existe en el
artefacto fuente** y no se incluyó porque no se fabricó.

Evidencia de su ausencia en el entorno de origen:

- El directorio `audit/` bajo `hasa-001-motor/` estaba **vacío**.
- La rutina de limpieza del entorno (`disk-cleanup`) lo removió por estarlo,
  registrándolo en su bitácora:
  `[2026-12-20 04:25:02] DELETED: /opt/data/investigaciones/hasa-001-motor/audit (empty dir)`
- Una búsqueda de `COMPONENTS*` en todo el sistema de archivos persistente del
  entorno no arrojó resultados.

La tabla de componentes con clasificación IS (implementación / pruebas /
clasificación `IMPLEMENTED_AND_TESTED`, `IMPLEMENTED_UNVERIFIED`, `DESIGNED_ONLY`,
`KNOWN_GAP`) está en `README.md`, sección **«Componentes (clasificación IS)»**.

Si el revisor necesita un desglose componente por componente más fino que el del
README, debe solicitarse como documento nuevo; no existe una versión previa
recuperable.

## Actualización v0.1.1

La revisión externa del artefacto v0.1 produjo dos hallazgos, corregidos en
v0.1.1 sin alterar ningún otro módulo:

- **H1** — mutabilidad del ledger por referencia (`hasa_motor/ledger.py`);
  corregido con copias defensivas profundas; 6 pruebas nuevas
  (`TestLedgerInmutabilidadH1`).
- **H2** — comando de ejecución del demo no reproducible desde el repo
  (`VALIDACION/COMANDOS.md`); corregido y ejecutado realmente.

Esta nota NO declara la auditoría adversarial de v0.1.1 completada: no lo
está. `audit/COMPONENTS.md` sigue sin existir y no se fabricó.
