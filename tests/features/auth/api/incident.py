from uuid import UUID

from features.incidents.api.v1.schemas import (
    AddIncidentNoteSchema,
    AssignIncidentSchema,
    CreateIncidentSchema,
    IncidentActionSchema,
    IncidentListQuerySchema,
    MarkIncidentDuplicateSchema,
    MitigateIncidentSchema,
    ReopenIncidentSchema,
    ResolveIncidentSchema,
    TriageIncidentSchema,
)
from features.incidents.application.dto import (
    AcknowledgeIncidentDTO,
    AddIncidentNoteDTO,
    AssignIncidentDTO,
    CloseIncidentDTO,
    CreateIncidentDTO,
    IncidentFiltersDTO,
    MarkIncidentDuplicateDTO,
    MitigateIncidentDTO,
    ReopenIncidentDTO,
    ResolveIncidentDTO,
    StartIncidentInvestigationDTO,
    TriageIncidentDTO,
)


def create_incident_converter(schema: CreateIncidentSchema) -> CreateIncidentDTO:
    return CreateIncidentDTO(
        title=schema.title,
        description=schema.description,
        severity=schema.severity,
        priority=schema.priority,
        source=schema.source,
        reporter_id=schema.reporter_id,
        affected_service_ids=tuple(schema.affected_service_ids),
    )


def triage_incident_converter(
    incident_id: UUID,
    schema: TriageIncidentSchema,
) -> TriageIncidentDTO:
    return TriageIncidentDTO(
        incident_id=incident_id,
        actor_id=schema.actor_id,
        severity=schema.severity,
        priority=schema.priority,
        category=schema.category,
    )


def assign_incident_converter(
    incident_id: UUID,
    schema: AssignIncidentSchema,
) -> AssignIncidentDTO:
    return AssignIncidentDTO(
        incident_id=incident_id,
        actor_id=schema.actor_id,
        responder_id=schema.responder_id,
        response_team_id=schema.response_team_id,
    )


def acknowledge_incident_converter(
    incident_id: UUID,
    schema: IncidentActionSchema,
) -> AcknowledgeIncidentDTO:
    return AcknowledgeIncidentDTO(
        incident_id=incident_id,
        actor_id=schema.actor_id,
    )


def start_incident_investigation_converter(
    incident_id: UUID,
    schema: IncidentActionSchema,
) -> StartIncidentInvestigationDTO:
    return StartIncidentInvestigationDTO(
        incident_id=incident_id,
        actor_id=schema.actor_id,
    )


def add_note_converter(
    incident_id: UUID,
    schema: AddIncidentNoteSchema,
) -> AddIncidentNoteDTO:
    return AddIncidentNoteDTO(
        incident_id=incident_id,
        author_id=schema.author_id,
        body=schema.body,
    )


def mitigate_incident_converter(
    incident_id: UUID,
    schema: MitigateIncidentSchema,
) -> MitigateIncidentDTO:
    return MitigateIncidentDTO(
        incident_id=incident_id,
        actor_id=schema.actor_id,
        summary=schema.summary,
    )


def resolve_incident_converter(
    incident_id: UUID,
    schema: ResolveIncidentSchema,
) -> ResolveIncidentDTO:
    return ResolveIncidentDTO(
        incident_id=incident_id,
        actor_id=schema.actor_id,
        summary=schema.summary,
        code=schema.code,
    )


def close_incident_converter(
    incident_id: UUID,
    schema: IncidentActionSchema,
) -> CloseIncidentDTO:
    return CloseIncidentDTO(
        incident_id=incident_id,
        actor_id=schema.actor_id,
    )


def reopen_incident_converter(
    incident_id: UUID,
    schema: ReopenIncidentSchema,
) -> ReopenIncidentDTO:
    return ReopenIncidentDTO(
        incident_id=incident_id,
        actor_id=schema.actor_id,
        reason=schema.reason,
    )


def mark_duplicate_converter(
    incident_id: UUID,
    schema: MarkIncidentDuplicateSchema,
) -> MarkIncidentDuplicateDTO:
    return MarkIncidentDuplicateDTO(
        incident_id=incident_id,
        actor_id=schema.actor_id,
        canonical_incident_id=schema.canonical_incident_id,
    )


def incident_filters_converter(
    schema: IncidentListQuerySchema,
) -> IncidentFiltersDTO:
    return IncidentFiltersDTO(**schema.model_dump())
