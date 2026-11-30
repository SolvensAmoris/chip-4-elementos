# Semántica de inclusión de alcances

## Regla
Cada alcance representa un conjunto de condiciones permitidas:
- C: condiciones permitidas por el claim.
- E: condiciones cubiertas por la ejecución y su evidencia.
- A: condiciones que acepta la autorización.

El validador exige E ⊆ C y A ⊆ E. Una inclusión válida no demuestra que el resultado se generalice a todo C. La inferencia estadística o causal requiere diseño, muestreo, controles y análisis propios.

## Representación de condiciones
Un escalar JSON representa un valor exacto, por ejemplo: {"alpha": 0.2, "operator": "A"}.

Un rango numérico requiere límites e inclusividad explícitos:

    {
      "temperature": {
        "kind": "range",
        "min": 18,
        "max": 25,
        "min_inclusive": true,
        "max_inclusive": true
      }
    }

Un conjunto enumera opciones permitidas: {"operator": {"kind": "set", "values": ["A", "B"]}}.

No se permiten descriptores con campos desconocidos, rangos invertidos o vacíos, límites no finitos, conjuntos vacíos ni valores duplicados.

## Dimensiones y omisiones
Las claves de condiciones deben coincidir entre claim.scope, evidence.execution_conditions y authorization.accepted_scope. Una dimensión ausente no significa “sin restricción”: significa que la inclusión no puede demostrarse y el registro se invalida. Los tres objetos declaran system, experiment y conditions.

## Límite de inferencia
La inclusión es una comprobación semántica de dominios, no una prueba de representatividad, potencia estadística, causalidad ni validez externa. Un único ensayo puntual normalmente respalda únicamente ese punto. Para autorizar un rango se necesita evidencia que cubra ese rango y una regla de agregación/aceptación definida por el protocolo.