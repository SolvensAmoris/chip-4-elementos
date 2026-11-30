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
    """True si el valor puntual inner está permitido por el dominio outer."""
    kind = outer.get("kind") if isinstance(outer, dict) else None
    if kind == "range":
        return _range_contains_value(outer, inner)
    if kind == "set":
        return any(_scalar_equal(inner, candidate) for candidate in outer["values"])
    return _scalar_equal(outer, inner)

def _points(conditions):
    return [conditions] if isinstance(conditions, dict) else conditions

def scope_contains(claim_scope, execution_scope):
    """Comprueba que cada punto ejecutado está dentro del dominio del claim."""
    if (
        claim_scope["system"] != execution_scope["system"]
        or claim_scope["experiment"] != execution_scope["experiment"]
    ):
        return False
    allowed = claim_scope["conditions"]
    for point in _points(execution_scope["conditions"]):
        if set(allowed) != set(point):
            return False
        if not all(_condition_contains(allowed[key], point[key]) for key in allowed):
            return False
    return True

def _point_equal(left, right):
    return set(left) == set(right) and all(
        _scalar_equal(left[key], right[key]) for key in left
    )

def execution_contains_authorization(execution_scope, accepted_scope):
    """La autorización solo puede aceptar puntos contenidos en la ejecución."""
    if (
        execution_scope["system"] != accepted_scope["system"]
        or execution_scope["experiment"] != accepted_scope["experiment"]
    ):
        return False
    executed = _points(execution_scope["conditions"])
    accepted = _points(accepted_scope["conditions"])
    return all(
        any(_point_equal(point, tested) for tested in executed)
        for point in accepted
    )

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
    if not execution_contains_authorization(
        record.evidence["execution_conditions"],
        record.authorization["accepted_scope"],
    ):
        issues.append("el alcance autorizado incluye condiciones que no fueron ejecutadas")

    if record.invariant["applicable"]:
        if not record.metric["definition"].strip() or not record.metric["units"].strip():
            issues.append("el invariante requiere métrica definida y unidades")
        if not record.invariant["measurement_method"].strip():
            issues.append("el invariante requiere método de medición")
    if issues:
        return ValidationReport(ValidationStatus.INVALID, tuple(issues))
    return ValidationReport(ValidationStatus.VALID, ())
