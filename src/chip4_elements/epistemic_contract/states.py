"""Estados independientes de validación, resultado y autorización."""

from enum import Enum


class ValidationStatus(str, Enum):
    VALID = "VALID"
    INVALID = "INVALID"
    INCOMPLETE = "INCOMPLETE"
    PENDING = "PENDING"
    REJECTED = "REJECTED"


class ExperimentalOutcome(str, Enum):
    SUPPORTED = "SUPPORTED"
    FAILED = "FAILED"
    INDETERMINATE = "INDETERMINATE"
    NOT_EVALUATED = "NOT_EVALUATED"


class AuthorizationStatus(str, Enum):
    NOT_REQUESTED = "NOT_REQUESTED"
    AUTHORIZED = "AUTHORIZED"
    DENIED = "DENIED"


class StateTransitionError(ValueError):
    """Raised when a state transition violates the contract."""


_VALIDATION_TRANSITIONS = {
    ValidationStatus.PENDING: {
        ValidationStatus.VALID, ValidationStatus.INVALID,
        ValidationStatus.INCOMPLETE, ValidationStatus.REJECTED,
    },
    ValidationStatus.INCOMPLETE: {ValidationStatus.PENDING, ValidationStatus.INVALID},
    ValidationStatus.INVALID: {ValidationStatus.PENDING},
    ValidationStatus.VALID: {ValidationStatus.PENDING, ValidationStatus.REJECTED},
    ValidationStatus.REJECTED: {ValidationStatus.PENDING},
}


def transition_validation(current, target):
    current = ValidationStatus(current)
    target = ValidationStatus(target)
    if target not in _VALIDATION_TRANSITIONS.get(current, set()):
        raise StateTransitionError(
            f"transición de validación no permitida: {current.value} -> {target.value}"
        )
    return target


def transition_authorization(current, target, validation, outcome):
    current = AuthorizationStatus(current)
    target = AuthorizationStatus(target)
    validation = ValidationStatus(validation)
    outcome = ExperimentalOutcome(outcome)
    if target == current:
        return target
    if current != AuthorizationStatus.NOT_REQUESTED:
        raise StateTransitionError("la autorización terminal no puede cambiarse directamente")
    if target == AuthorizationStatus.AUTHORIZED:
        if validation != ValidationStatus.VALID:
            raise StateTransitionError("solo un registro VALID puede autorizarse")
        if outcome == ExperimentalOutcome.NOT_EVALUATED:
            raise StateTransitionError("no se puede autorizar un resultado no evaluado")
    if target not in {AuthorizationStatus.AUTHORIZED, AuthorizationStatus.DENIED}:
        raise StateTransitionError("destino de autorización no permitido")
    return target


def may_publish_result(validation, outcome, authorization):
    """Publica resultados evaluados y autorizados, positivos o negativos."""
    return (
        ValidationStatus(validation) == ValidationStatus.VALID
        and AuthorizationStatus(authorization) == AuthorizationStatus.AUTHORIZED
        and ExperimentalOutcome(outcome) != ExperimentalOutcome.NOT_EVALUATED
    )


def may_publish_conclusion(validation, outcome, authorization):
    """Una conclusión positiva exige resultado SUPPORTED y autorización."""
    return (
        may_publish_result(validation, outcome, authorization)
        and ExperimentalOutcome(outcome) == ExperimentalOutcome.SUPPORTED
    )
