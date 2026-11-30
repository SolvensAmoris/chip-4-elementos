"""Validación semántica, pre-registro y límites de alcance."""

from dataclasses import dataclass
from .schema import ContractRecord, SchemaError
from .states import ValidationStatus


@dataclass(frozen=True)
class ValidationReport:
    status: ValidationStatus
    issues: tuple[str, ...]


def _scope_is_subset(accepted, tested):
    if accepted["system"] != tested["system"]:
        return False, "el sistema aceptado excede o difiere del sistema ensayado"
    if accepted["experiment"] != tested["experiment"]:
        return False, "el experimento aceptado difiere del experimento ensayado"
    tested_conditions = tested["conditions"]
    accepted_conditions = accepted["conditions"]
    # La aceptación debe conservar todas las condiciones ensayadas. Puede añadir
    # restricciones adicionales, pero no omitir condiciones ni ampliar sus valores.
    for key, value in tested_conditions.items():
        if key not in accepted_conditions or accepted_conditions[key] != value:
            return False, f"la condición ensayada {key!r} no queda preservada en el alcance aceptado"
    return True, ""


def validate_record(raw) -> ValidationReport:
    try:
        record = ContractRecord.from_dict(raw)
    except SchemaError as exc:
        message = str(exc)
        status = ValidationStatus.INCOMPLETE if "faltan campos" in message else ValidationStatus.INVALID
        return ValidationReport(status, (message,))

    issues = []
    if record.tolerance["established_before_execution"] is not True:
        issues.append("la tolerancia no fue establecida antes de la ejecución")
    if not record.tolerance["justification"].strip():
        issues.append("la tolerancia carece de justificación")
    if record.invariant["applicable"]:
        if not record.invariant["measurement_method"].strip():
            issues.append("el invariante requiere método de medición")
        if not record.metric["definition"].strip() or not record.metric["units"].strip():
            issues.append("el invariante requiere métrica definida y unidades")

    contained, reason = _scope_is_subset(
        record.authorization["accepted_scope"], record.claim["scope"]
    )
    if not contained:
        issues.append(reason)

    if issues:
        return ValidationReport(ValidationStatus.INVALID, tuple(issues))
    return ValidationReport(ValidationStatus.VALID, ())
