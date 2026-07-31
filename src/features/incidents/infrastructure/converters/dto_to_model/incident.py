from datetime import datetime
from uuid import UUID

from features.incidents.application.dto import (
    CreateIncidentDTO,
    IncidentDTO,
    IncidentEventType,
    IncidentStatus,
)
from features.incidents.infrastructure.models import (
    Incident,
    IncidentEvent,
    IncidentNote,
)


def create_incident_model(
    dto: CreateIncidentDTO,
    now: datetime,
) -> Incident:
    return Incident(
        title=dto.title.strip(),
        description=dto.description.strip(),
        status=IncidentStatus.REPORTED.value,
        severity=dto.severity.value,
        priority=dto.priority.value,
        source=dto.source.value,
        reporter_id=dto.reporter_id,
        reported_at=now,
        created_at=now,
        updated_at=now,
    )


def update_incident_model(
    model: Incident,
    dto: IncidentDTO,
) -> Incident:
    model.status = dto.status.value
    model.severity = dto.severity.value
    model.priority = dto.priority.value
    model.responder_id = dto.responder_id
    model.response_team_id = dto.response_team_id
    model.category = dto.category
    model.acknowledged_at = dto.acknowledged_at
    model.mitigated_at = dto.mitigated_at
    model.resolved_at = dto.resolved_at
    model.closed_at = dto.closed_at
    model.resolution_summary = dto.resolution.summary if dto.resolution else None
    model.resolution_code = dto.resolution.code.value if dto.resolution else None
    model.duplicate_of_id = dto.duplicate_of_id
    model.updated_at = dto.updated_at
    return model


def create_incident_event_model(
    *,
    incident_id: UUID,
    event_type: IncidentEventType,
    actor_id: UUID,
    details: dict[str, object],
    occurred_at: datetime,
) -> IncidentEvent:
    return IncidentEvent(
        incident_id=incident_id,
        event_type=event_type.value,
        actor_id=actor_id,
        details=details,
        occurred_at=occurred_at,
    )


def create_incident_note_model(
    *,
    incident_id: UUID,
    author_id: UUID,
    body: str,
    created_at: datetime,
) -> IncidentNote:
    return IncidentNote(
        incident_id=incident_id,
        author_id=author_id,
        body=body,
        created_at=created_at,
    )
