"""Validación semántica, prerregistro y límites del alcance ensayado."""

from dataclasses import dataclass
from .schema import ContractRecord, IncompleteRecordError, SchemaError, compute_protocol_hash
from .states import ValidationStatus


@dataclass(frozen=True)
class ValidationReport:
    status: ValidationStatus
    issues: tuple[str, ...]


def _same_scope(accepted, tested):
    # Política inicial fail-closed: igualdad exacta; no infiere rangos.
    return (
        accepted["system"] == tested["system"]
        and accepted["experiment"] == tested["experiment"]
        and accepted["conditions"] == tested["conditions"]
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

    if not _same_scope(
        record.authorization["accepted_scope"],
        record.evidence["execution_conditions"],
    ):
        issues.append("el alcance aceptado no coincide con las condiciones realmente ejecutadas")

    if not _same_scope(
        record.claim["scope"],
        record.evidence["execution_conditions"],
    ):
        issues.append("el alcance del claim no coincide con las condiciones realmente ejecutadas")

    if record.invariant["applicable"]:
        if not record.metric["definition"].strip() or not record.metric["units"].strip():
            issues.append("el invariante requiere métrica definida y unidades")
        if not record.invariant["measurement_method"].strip():
            issues.append("el invariante requiere método de medición")

    if issues:
        return ValidationReport(ValidationStatus.INVALID, tuple(issues))
    return ValidationReport(ValidationStatus.VALID, ())
