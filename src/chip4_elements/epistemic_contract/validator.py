"""Validación semántica, prerregistro y límites del alcance ensayado."""
from dataclasses import dataclass
from .schema import ContractRecord, IncompleteRecordError, SchemaError, compute_protocol_hash
from .states import ValidationStatus

@dataclass(frozen=True)
class ValidationReport:
    status: ValidationStatus
    issues: tuple[str, ...]

def _scalar_equal(left, right):
    return type(left) is type(right) and left == right

def _range_contains(outer, inner):
    if inner["min"] < outer["min"] or inner["max"] > outer["max"]:
        return False
    if inner["min"] == outer["min"] and inner["min_inclusive"] and not outer["min_inclusive"]:
        return False
    if inner["max"] == outer["max"] and inner["max_inclusive"] and not outer["max_inclusive"]:
        return False
    return True

def _range_contains_value(domain, value):
    if not isinstance(value, (int, float)) or isinstance(value, bool):
        return False
    lower = value > domain["min"] or (value == domain["min"] and domain["min_inclusive"])
    upper = value < domain["max"] or (value == domain["max"] and domain["max_inclusive"])
    return lower and upper

def _condition_contains(outer, inner):
    """True cuando el dominio inner está enteramente dentro de outer."""
    outer_kind = outer.get("kind") if isinstance(outer, dict) else None
    inner_kind = inner.get("kind") if isinstance(inner, dict) else None
    if outer_kind == "range":
        if inner_kind == "range":
            return _range_contains(outer, inner)
        if inner_kind == "set":
            return all(_range_contains_value(outer, value) for value in inner["values"])
        return _range_contains_value(outer, inner)
    if outer_kind == "set":
        allowed = outer["values"]
        if inner_kind == "set":
            return all(any(_scalar_equal(v, candidate) for candidate in allowed) for v in inner["values"])
        if inner_kind == "range":
            return False
        return any(_scalar_equal(inner, candidate) for candidate in allowed)
    if inner_kind in {"range", "set"}:
        return False
    return _scalar_equal(outer, inner)

def scope_contains(outer, inner):
    """True si todo el alcance inner está permitido por outer."""
    if outer["system"] != inner["system"] or outer["experiment"] != inner["experiment"]:
        return False
    outer_conditions, inner_conditions = outer["conditions"], inner["conditions"]
    if set(outer_conditions) != set(inner_conditions):
        return False
    return all(_condition_contains(outer_conditions[key], inner_conditions[key]) for key in outer_conditions)

def validate_record(raw) -> ValidationReport:
    try:
        record = ContractRecord.from_dict(raw)
    except IncompleteRecordError as exc:
        return ValidationReport(ValidationStatus.INCOMPLETE, (str(exc),))
    except SchemaError as exc:
        return ValidationReport(ValidationStatus.INVALID, (str(exc),))

    issues = []
    if record.tolerance["established_before_execution"] is not True:
        issues.append("la tolerancia no fue establecida antes de la ejecución")
    try:
        expected_hash = compute_protocol_hash(raw)
    except (TypeError, ValueError):
        expected_hash = None
    if expected_hash is None or record.protocol["protocol_hash"] != expected_hash:
        issues.append("la huella del protocolo no coincide con el contenido prerregistrado")
    if record.evidence["protocol_hash"] != record.protocol["protocol_hash"]:
        issues.append("la ejecución no referencia la huella del protocolo prerregistrado")
    if record.evidence["deviations"] and record.evidence["analysis_type"] != "EXPLORATORY":
        issues.append("una ejecución con desviaciones debe clasificarse como EXPLORATORY")

    if not scope_contains(record.claim["scope"], record.evidence["execution_conditions"]):
        issues.append("el alcance ejecutado no está contenido en el alcance declarado por el claim")
    if not scope_contains(record.evidence["execution_conditions"], record.authorization["accepted_scope"]):
        issues.append("el alcance autorizado excede las condiciones realmente ejecutadas")

    if record.invariant["applicable"]:
        if not record.metric["definition"].strip() or not record.metric["units"].strip():
            issues.append("el invariante requiere métrica definida y unidades")
        if not record.invariant["measurement_method"].strip():
            issues.append("el invariante requiere método de medición")
    if issues:
        return ValidationReport(ValidationStatus.INVALID, tuple(issues))
    return ValidationReport(ValidationStatus.VALID, ())
