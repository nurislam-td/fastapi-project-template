from collections.abc import Mapping
from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum, auto
from uuid import UUID

from shared.contrib.application.dto import DTO


class IncidentStatus(StrEnum):
    REPORTED = auto()
    TRIAGED = auto()
    INVESTIGATING = auto()
    MITIGATED = auto()
    RESOLVED = auto()
    CLOSED = auto()
    DUPLICATE = auto()


class IncidentSeverity(StrEnum):
    CRITICAL = auto()
    HIGH = auto()
    MEDIUM = auto()
    LOW = auto()


class IncidentPriority(StrEnum):
    URGENT = auto()
    HIGH = auto()
    NORMAL = auto()
    LOW = auto()


class IncidentSource(StrEnum):
    USER = auto()
    MONITORING = auto()
    EMPLOYEE = auto()
    INTEGRATION = auto()
    OTHER = auto()


class IncidentResolutionCode(StrEnum):
    FIXED = auto()
    WORKAROUND = auto()
    NO_ACTION = auto()


class IncidentEventType(StrEnum):
    REPORTED = auto()
    TRIAGED = auto()
    ASSIGNED = auto()
    ACKNOWLEDGED = auto()
    INVESTIGATION_STARTED = auto()
    NOTE_ADDED = auto()
    MITIGATED = auto()
    RESOLVED = auto()
    CLOSED = auto()
    REOPENED = auto()
    MARKED_DUPLICATE = auto()


@dataclass(frozen=True, slots=True)
class CreateIncidentDTO(DTO):
    title: str
    description: str
    severity: IncidentSeverity
    priority: IncidentPriority
    source: IncidentSource
    reporter_id: UUID
    affected_service_ids: tuple[UUID, ...] = ()


@dataclass(frozen=True, slots=True)
class TriageIncidentDTO(DTO):
    incident_id: UUID
    actor_id: UUID
    severity: IncidentSeverity
    priority: IncidentPriority
    category: str | None = None


@dataclass(frozen=True, slots=True)
class AssignIncidentDTO(DTO):
    incident_id: UUID
    actor_id: UUID
    responder_id: UUID | None = None
    response_team_id: UUID | None = None


@dataclass(frozen=True, slots=True)
class AcknowledgeIncidentDTO(DTO):
    incident_id: UUID
    actor_id: UUID


@dataclass(frozen=True, slots=True)
class StartIncidentInvestigationDTO(DTO):
    incident_id: UUID
    actor_id: UUID


@dataclass(frozen=True, slots=True)
class AddIncidentNoteDTO(DTO):
    incident_id: UUID
    author_id: UUID
    body: str


@dataclass(frozen=True, slots=True)
class MitigateIncidentDTO(DTO):
    incident_id: UUID
    actor_id: UUID
    summary: str


@dataclass(frozen=True, slots=True)
class ResolveIncidentDTO(DTO):
    incident_id: UUID
    actor_id: UUID
    summary: str
    code: IncidentResolutionCode


@dataclass(frozen=True, slots=True)
class CloseIncidentDTO(DTO):
    incident_id: UUID
    actor_id: UUID


@dataclass(frozen=True, slots=True)
class ReopenIncidentDTO(DTO):
    incident_id: UUID
    actor_id: UUID
    reason: str


@dataclass(frozen=True, slots=True)
class MarkIncidentDuplicateDTO(DTO):
    incident_id: UUID
    actor_id: UUID
    canonical_incident_id: UUID


@dataclass(frozen=True, slots=True)
class IncidentFiltersDTO(DTO):
    status: IncidentStatus | None = None
    severity: IncidentSeverity | None = None
    priority: IncidentPriority | None = None
    reporter_id: UUID | None = None
    responder_id: UUID | None = None
    limit: int = 50
    offset: int = 0


@dataclass(frozen=True, slots=True)
class IncidentResolutionDTO(DTO):
    summary: str
    code: IncidentResolutionCode


@dataclass(frozen=True, slots=True)
class IncidentDTO(DTO):
    id: UUID
    number: str
    title: str
    description: str
    status: IncidentStatus
    severity: IncidentSeverity
    priority: IncidentPriority
    source: IncidentSource
    reporter_id: UUID
    responder_id: UUID | None
    response_team_id: UUID | None
    affected_service_ids: tuple[UUID, ...]
    category: str | None
    acknowledged_at: datetime | None
    mitigated_at: datetime | None
    resolved_at: datetime | None
    closed_at: datetime | None
    resolution: IncidentResolutionDTO | None
    duplicate_of_id: UUID | None
    reported_at: datetime
    created_at: datetime
    updated_at: datetime
    version: int


@dataclass(frozen=True, slots=True)
class IncidentNoteDTO(DTO):
    id: UUID
    incident_id: UUID
    author_id: UUID
    body: str
    created_at: datetime


@dataclass(frozen=True, slots=True)
class IncidentEventDTO(DTO):
    id: UUID
    incident_id: UUID
    event_type: IncidentEventType
    actor_id: UUID
    details: Mapping[str, object]
    occurred_at: datetime
