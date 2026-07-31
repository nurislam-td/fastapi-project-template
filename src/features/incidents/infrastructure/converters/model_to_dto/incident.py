from uuid import UUID

from features.incidents.application.dto import (
    IncidentDTO,
    IncidentEventDTO,
    IncidentEventType,
    IncidentNoteDTO,
    IncidentPriority,
    IncidentResolutionCode,
    IncidentResolutionDTO,
    IncidentSeverity,
    IncidentSource,
    IncidentStatus,
)
from features.incidents.infrastructure.models import (
    Incident,
    IncidentEvent,
    IncidentNote,
)


def incident_converter(
    model: Incident,
    affected_service_ids: tuple[UUID, ...],
) -> IncidentDTO:
    resolution = None
    if model.resolution_summary is not None and model.resolution_code is not None:
        resolution = IncidentResolutionDTO(
            summary=model.resolution_summary,
            code=IncidentResolutionCode(model.resolution_code),
        )
    return IncidentDTO(
        id=model.id,
        number=model.number,
        title=model.title,
        description=model.description,
        status=IncidentStatus(model.status),
        severity=IncidentSeverity(model.severity),
        priority=IncidentPriority(model.priority),
        source=IncidentSource(model.source),
        reporter_id=model.reporter_id,
        responder_id=model.responder_id,
        response_team_id=model.response_team_id,
        affected_service_ids=affected_service_ids,
        category=model.category,
        acknowledged_at=model.acknowledged_at,
        mitigated_at=model.mitigated_at,
        resolved_at=model.resolved_at,
        closed_at=model.closed_at,
        resolution=resolution,
        duplicate_of_id=model.duplicate_of_id,
        reported_at=model.reported_at,
        created_at=model.created_at,
        updated_at=model.updated_at,
        version=model.version,
    )


def incident_note_converter(model: IncidentNote) -> IncidentNoteDTO:
    return IncidentNoteDTO(
        id=model.id,
        incident_id=model.incident_id,
        author_id=model.author_id,
        body=model.body,
        created_at=model.created_at,
    )


def incident_event_converter(model: IncidentEvent) -> IncidentEventDTO:
    return IncidentEventDTO(
        id=model.id,
        incident_id=model.incident_id,
        event_type=IncidentEventType(model.event_type),
        actor_id=model.actor_id,
        details=model.details,
        occurred_at=model.occurred_at,
    )
