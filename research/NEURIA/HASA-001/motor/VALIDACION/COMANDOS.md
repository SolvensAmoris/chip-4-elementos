# Comandos y configuración de la corrida de validación

Fecha de la corrida empaquetada: 2026-12-20 (UTC).
Entorno de ejecución:

- Python 3.14.9 (CPython, `python3`)
- Linux 6.12.122-fly
- Dependencias: **stdlib únicamente**. Sin red, sin reloj, sin aleatoriedad
  no sembrada. No hay archivo `requirements.txt` porque no hay dependencias
  externas.

## 1. Suite de pruebas (44 pruebas)

Ejecutado desde la raíz del proyecto (`hasa-001-motor/`):

```
cd /opt/data/investigaciones/hasa-001-motor
python3 -m unittest discover -s tests -v
```

Resultado: `Ran 44 tests in 0.014s` · `OK` · código de salida `0`.
Salida íntegra (modo verbose, prueba por prueba): `VALIDACION/run-validation.txt`.

## 2. Demo de resumen (`demo_resumen.py`)

El script `VALIDACION/demo_resumen.py` vive originalmente en un directorio de
trabajo distinto al del paquete. Por eso requiere exponer el paquete en el
`PYTHONPATH` (Python antepone al `sys.path` el directorio del script, no el
directorio de trabajo):

```
cd /opt/data/investigaciones/hasa-001-motor
PYTHONPATH=. python3 demo_resumen.py
```

Resultado: código de salida `0`. Salida íntegra: `VALIDACION/demo-run.txt`.

Comando equivalente de una sola línea, sin script:

```
python3 -c "from hasa_motor.engine import EngineConfig, run; import json; \
    print(json.dumps(run(EngineConfig()), indent=1)[:2000])"
```

## 3. `run_hash` y determinismo

```
PYTHONPATH=. python3 -c "
from hasa_motor.engine import EngineConfig, run
a = run(EngineConfig())['results']['run_hash']
b = run(EngineConfig())['results']['run_hash']
print(a); print(b)
"
```

Observado en la corrida empaquetada:

- `run_hash` = `fcf514653c4f132907e6dbf7c80647e19d360b46ec6ae6f79e10a3b9b8ade918`
- Dos ejecuciones de `run(EngineConfig())` en el mismo proceso producen el
  mismo hash: determinismo **CONFIRMADO** en este entorno.
- El hash coincide con el producido por `demo_resumen.py` en la misma corrida.

Nota: el `run_hash` es un hash de las configuraciones de la corrida (ver
`engine.py`); reproducirlo en otra máquina confirma la plomería determinista,
no la validez científica (`REPRODUCIBLE != REPLICADO`, ver `STATUS.md`).

## 4. Advertencia de entorno

`Python 3.14.9` es la versión disponible en el entorno de origen. El README
declara compatibilidad con Python >= 3.10. Si el revisor ejecuta en una versión
distinta y observa divergencias, debe reportarse como dato de entorno, no como
defecto del artefacto.
