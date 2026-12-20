"""Medición externa de retención (componente SEPARADO de los operadores).

Declaración D3 (independencia extractor/O_beh): este módulo es el
EXTRACTOR EXTERNO de contabilidad de retención. No es el extractor de
calibración de equivalencia de canales (que exige corpus de verdad conocida
y umbrales congelados: CALIBRATION_MISSING aquí), y NINGÚN operador del
agente (O_sym/O_beh) importa o reutiliza esta lógica. El agente ve
observaciones brutas; la medición ocurre fuera del runtime de agentes
(control 6/14 de v0.4).
"""

from .narrative import Narrative, NUCLEAR_TRAITS, SCHEMA_FIELDS

MEASUREMENT_VERSION = "MEASURE/0.1"


def measure_retention(src: Narrative, elab: Narrative) -> dict:
    """Retención de rasgos de R_src en R_elab, por campo y nuclear."""
    per_field = {}
    for f in SCHEMA_FIELDS:
        s, e = src.trait_value(f), elab.trait_value(f)
        per_field[f] = {"present_src": s is not None,
                        "present_elab": e is not None,
                        "equal": s == e}
    nuclear = [f for f in NUCLEAR_TRAITS]
    kept = sum(1 for f in nuclear
               if src.trait_value(f) is not None
               and src.trait_value(f) == elab.trait_value(f))
    total_src = sum(1 for f in SCHEMA_FIELDS if src.trait_value(f) is not None)
    kept_total = sum(1 for f in SCHEMA_FIELDS
                     if src.trait_value(f) is not None
                     and src.trait_value(f) == elab.trait_value(f))
    dropped = tuple(src.dropped_fields(elab))
    return {
        "version": MEASUREMENT_VERSION,
        "per_field": per_field,
        "nuclear_kept": kept,
        "nuclear_total": len(nuclear),
        "kept": kept_total,
        "total_src": total_src,
        "retention": (kept_total / total_src) if total_src else None,
        "distance": src.distance(elab),
        "dropped_fields": list(dropped),
    }