# Semántica de inclusión de alcances

## Regla
Cada alcance representa un conjunto de condiciones permitidas:
- C: condiciones permitidas por el claim.
- E: puntos completos realmente ejecutados y respaldados por evidencia.
- A: puntos que acepta la autorización.

El validador exige E ⊆ C y A ⊆ E. Una inclusión válida no demuestra que el resultado se generalice a todo C. La inferencia estadística o causal requiere diseño, muestreo, controles y análisis propios.

## Representación del claim
El claim declara un dominio por dimensión. Un escalar JSON representa un valor exacto, un rango declara límites e inclusividad y un conjunto enumera opciones permitidas.

Ejemplo de rango: {"temperature": {"kind": "range", "min": 18, "max": 25, "min_inclusive": true, "max_inclusive": true}}.

Ejemplo de conjunto: {"operator": {"kind": "set", "values": ["A", "B"]}}.

## Representación de ejecución y autorización
La ejecución y la autorización no pueden declarar rangos como si fueran cobertura observada. Sus condiciones contienen un punto completo (objeto) o una lista de puntos completos (lista de objetos). Cada punto debe declarar las mismas dimensiones y valores escalares exactos.

Ejemplo de dos ejecuciones: [{"temperature": 18, "alpha": 0.1}, {"temperature": 25, "alpha": 0.3}]. La lista conserva las combinaciones observadas. No se interpreta como el producto cartesiano de valores independientes: (18, 0.3) no queda probado por haber ejecutado (18, 0.1) y (25, 0.3).

La autorización solo puede enumerar puntos que aparecen en la ejecución. Para autorizar un intervalo continuo se necesitará un modelo de cobertura y evidencia específico; este contrato no lo presume.

## Dimensiones y omisiones
Las claves de condiciones deben coincidir entre claim.scope, evidence.execution_conditions y authorization.accepted_scope. Una dimensión ausente o una colección vacía no significa “sin restricción”: impide demostrar la inclusión y se clasifica como incompleta. Los objetos de alcance declaran system, experiment y conditions.

Los descriptores desconocidos, campos adicionales en el objeto de alcance, rangos invertidos o vacíos, límites no finitos, conjuntos vacíos y duplicados se rechazan.

## Límite de inferencia
La inclusión es una comprobación semántica de dominios, no una prueba de representatividad, potencia estadística, causalidad ni validez externa. Un único ensayo puntual normalmente respalda únicamente ese punto. Para sostener una generalización se requiere un protocolo de muestreo y análisis que la justifique.