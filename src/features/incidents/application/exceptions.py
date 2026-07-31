from dataclasses import dataclass
from typing import ClassVar, Literal
from uuid import UUID

from shared.contrib.application.exceptions import AppError

from .dto import IncidentStatus


@dataclass(frozen=True, eq=False, slots=True)
class IncidentNotFoundError(AppError):
    reason_code: ClassVar[Literal["INCIDENT_NOT_FOUND"]] = "INCIDENT_NOT_FOUND"
    incident_id: UUID

    @property
    def message(self) -> str:
        return f"Incident {self.incident_id} was not found"


@dataclass(frozen=True, eq=False, slots=True)
class InvalidIncidentTransitionError(AppError):
    reason_code: ClassVar[Literal["INVALID_INCIDENT_TRANSITION"]] = (
        "INVALID_INCIDENT_TRANSITION"
    )
    incident_id: UUID
    status: IncidentStatus
    action: str

    @property
    def message(self) -> str:
        return (
            f"Cannot {self.action} incident {self.incident_id} in {self.status} status"
        )


@dataclass(frozen=True, eq=False, slots=True)
class InvalidIncidentAssignmentError(AppError):
    reason_code: ClassVar[Literal["INVALID_INCIDENT_ASSIGNMENT"]] = (
        "INVALID_INCIDENT_ASSIGNMENT"
    )

    @property
    def message(self) -> str:
        return "A responder or response team is required"


@dataclass(frozen=True, eq=False, slots=True)
class InvalidDuplicateIncidentError(AppError):
    reason_code: ClassVar[Literal["INVALID_DUPLICATE_INCIDENT"]] = (
        "INVALID_DUPLICATE_INCIDENT"
    )
    incident_id: UUID
    canonical_incident_id: UUID

    @property
    def message(self) -> str:
        return (
            f"Incident {self.incident_id} cannot be marked as a duplicate of "
            f"{self.canonical_incident_id}"
        )


@dataclass(frozen=True, eq=False, slots=True)
class ConcurrentIncidentUpdateError(AppError):
    reason_code: ClassVar[Literal["CONCURRENT_INCIDENT_UPDATE"]] = (
        "CONCURRENT_INCIDENT_UPDATE"
    )
    incident_id: UUID

    @property
    def message(self) -> str:
        return f"Incident {self.incident_id} was modified concurrently"


@dataclass(frozen=True, eq=False, slots=True)
class InvalidIncidentDataError(AppError):
    reason_code: ClassVar[Literal["INVALID_INCIDENT_DATA"]] = "INVALID_INCIDENT_DATA"
    field: str

    @property
    def message(self) -> str:
        return f"Incident field {self.field} must not be blank"
