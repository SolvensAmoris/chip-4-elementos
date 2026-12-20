# Comandos y configuración de la corrida de validación — v0.1.1

Fecha de la corrida registrada: 2026-12-20 (UTC).
Entorno de ejecución:

- Python 3.14.9 (CPython, `python3`)
- Linux 6.12.122-fly
- Dependencias: **stdlib únicamente**. Sin red, sin reloj, sin aleatoriedad
  no sembrada. No hay archivo `requirements.txt` porque no hay dependencias
  externas.

> **Corrección H2 (v0.1.1):** la versión v0.1 de este archivo documentaba la
> ejecución del demo con una ruta externa al repositorio
> (`cd /opt/data/investigaciones/hasa-001-motor` + `python3 demo_resumen.py`),
> que no es reproducible desde el árbol del repo. El comando correcto desde
> la raíz del proyecto (`research/NEURIA/HASA-001/motor/`) es
> `PYTHONPATH=. python3 VALIDACION/demo_resumen.py`. Fue ejecutado realmente
> en esta versión; su salida está en `VALIDACION/demo-run.txt`.

Todos los comandos se ejecutan desde la raíz del proyecto
(`research/NEURIA/HASA-001/motor/`):

```
cd research/NEURIA/HASA-001/motor
```

## 1. Compilación de todos los módulos

```
PYTHONPYCACHEPREFIX=/tmp/compile-cache python3 -m compileall -q hasa_motor tests
```

Resultado v0.1.1: compilación sin errores (17 archivos del proyecto).
El prefijo de caché evita ensuciar el árbol con `__pycache__/`.

## 2. Suite de pruebas (50 pruebas)

```
PYTHONPATH=. python3 -m unittest discover -s tests -v
```

Resultado v0.1.1: `Ran 50 tests in 0.022s` · `OK` · código de salida `0`.
Son las 44 pruebas de v0.1 más las 6 de inmutabilidad del ledger (H1) en
`TestLedgerInmutabilidadH1`. Ninguna prueba existente fue eliminada ni
modificada en su aserción.
Salida íntegra (modo verbose, prueba por prueba): `VALIDACION/run-validation.txt`.

## 3. Demo de resumen (comando corregido, H2)

```
PYTHONPATH=. python3 VALIDACION/demo_resumen.py
```

Resultado v0.1.1: código de salida `0`.
`run_hash: fcf514653c4f1329 | entradas ledger: 53 | ledger: PASS`.
Salida íntegra: `VALIDACION/demo-run.txt`.

Comando equivalente de una sola línea, sin script:

```
PYTHONPATH=. python3 -c "from hasa_motor.engine import EngineConfig, run; import json; \
    print(json.dumps(run(EngineConfig()), indent=1)[:2000])"
```

## 4. Dos ejecuciones independientes y determinismo

Dos procesos separados:

```
PYTHONPATH=. python3 -c "from hasa_motor.engine import EngineConfig, run; print(run(EngineConfig())['results']['run_hash'])"
```

Observado en la corrida v0.1.1:

- ejecución A = ejecución B =
  `fcf514653c4f132907e6dbf7c80647e19d360b46ec6ae6f79e10a3b9b8ade918`
- Determinismo **CONFIRMADO** en este entorno.
- El hash es **idéntico al de v0.1**: la corrección H1 (copias defensivas)
  no altera el contenido hasheado de la cadena, solo aísla las referencias.

Nota: el `run_hash` es el hash de cabeza del ledger al final de la corrida
(ver `engine.py`); reproducirlo en otra máquina confirma la plomería
determinista, no la validez científica (`REPRODUCIBLE != REPLICADO`, ver
`STATUS.md`).

## 5. Advertencia de entorno

`Python 3.14.9` es la versión disponible en el entorno de origen. El README
declara compatibilidad con Python >= 3.10. Si el revisor ejecuta en una
versión distinta y observa divergencias, debe reportarse como dato de
entorno, no como defecto del artefacto.
