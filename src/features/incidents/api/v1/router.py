from typing import Annotated
from uuid import UUID

from diwire import Injected, Scope, resolver_context
from fastapi import APIRouter, Query, status

from features.incidents.api.routes import IncidentAPIRoute
from features.incidents.api.v1.converters import (
    acknowledge_incident_converter,
    add_note_converter,
    assign_incident_converter,
    close_incident_converter,
    create_incident_converter,
    incident_filters_converter,
    mark_duplicate_converter,
    mitigate_incident_converter,
    reopen_incident_converter,
    resolve_incident_converter,
    start_incident_investigation_converter,
    triage_incident_converter,
)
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
    IncidentDTO,
    IncidentEventDTO,
    IncidentNoteDTO,
)
from features.incidents.application.exceptions import (
    ConcurrentIncidentUpdateError,
    IncidentNotFoundError,
    InvalidDuplicateIncidentError,
    InvalidIncidentAssignmentError,
    InvalidIncidentDataError,
    InvalidIncidentTransitionError,
)
from features.incidents.application.use_cases import (
    AcknowledgeIncidentHandler,
    AddIncidentNoteHandler,
    AssignIncidentHandler,
    CloseIncidentHandler,
    CreateIncidentHandler,
    GetIncidentHandler,
    GetIncidentTimelineHandler,
    ListIncidentsHandler,
    MarkIncidentDuplicateHandler,
    MitigateIncidentHandler,
    ReopenIncidentHandler,
    ResolveIncidentHandler,
    StartIncidentInvestigationHandler,
    TriageIncidentHandler,
)
from shared.contrib.api import raises

router = APIRouter(route_class=IncidentAPIRoute)


@router.post("/", status_code=status.HTTP_201_CREATED)
@raises(InvalidIncidentDataError)
@resolver_context.inject(scope=Scope.REQUEST)
async def create_incident(
    payload: CreateIncidentSchema,
    handler: Injected[CreateIncidentHandler],
) -> IncidentDTO:
    return await handler.call(create_incident_converter(payload))


@router.get("/")
@resolver_context.inject(scope=Scope.REQUEST)
async def list_incidents(
    filters: Annotated[IncidentListQuerySchema, Query()],
    handler: Injected[ListIncidentsHandler],
) -> list[IncidentDTO]:
    return await handler.call(incident_filters_converter(filters))


@router.get("/{incident_id}")
@raises(IncidentNotFoundError)
@resolver_context.inject(scope=Scope.REQUEST)
async def get_incident(
    incident_id: UUID,
    handler: Injected[GetIncidentHandler],
) -> IncidentDTO:
    return await handler.call(incident_id)


@router.post("/{incident_id}/triage")
@raises(
    IncidentNotFoundError,
    InvalidIncidentTransitionError,
    ConcurrentIncidentUpdateError,
)
@resolver_context.inject(scope=Scope.REQUEST)
async def triage_incident(
    incident_id: UUID,
    payload: TriageIncidentSchema,
    handler: Injected[TriageIncidentHandler],
) -> IncidentDTO:
    return await handler.call(
        triage_incident_converter(incident_id, payload),
    )


@router.post("/{incident_id}/assign")
@raises(
    IncidentNotFoundError,
    InvalidIncidentAssignmentError,
    InvalidIncidentTransitionError,
    ConcurrentIncidentUpdateError,
)
@resolver_context.inject(scope=Scope.REQUEST)
async def assign_incident(
    incident_id: UUID,
    payload: AssignIncidentSchema,
    handler: Injected[AssignIncidentHandler],
) -> IncidentDTO:
    return await handler.call(
        assign_incident_converter(incident_id, payload),
    )


@router.post("/{incident_id}/acknowledge")
@raises(
    IncidentNotFoundError,
    InvalidIncidentAssignmentError,
    InvalidIncidentTransitionError,
    ConcurrentIncidentUpdateError,
)
@resolver_context.inject(scope=Scope.REQUEST)
async def acknowledge_incident(
    incident_id: UUID,
    payload: IncidentActionSchema,
    handler: Injected[AcknowledgeIncidentHandler],
) -> IncidentDTO:
    return await handler.call(
        acknowledge_incident_converter(incident_id, payload),
    )


@router.post("/{incident_id}/investigation")
@raises(
    IncidentNotFoundError,
    InvalidIncidentTransitionError,
    ConcurrentIncidentUpdateError,
)
@resolver_context.inject(scope=Scope.REQUEST)
async def start_incident_investigation(
    incident_id: UUID,
    payload: IncidentActionSchema,
    handler: Injected[StartIncidentInvestigationHandler],
) -> IncidentDTO:
    return await handler.call(
        start_incident_investigation_converter(incident_id, payload),
    )


@router.post("/{incident_id}/notes", status_code=status.HTTP_201_CREATED)
@raises(
    IncidentNotFoundError,
    InvalidIncidentDataError,
    InvalidIncidentTransitionError,
)
@resolver_context.inject(scope=Scope.REQUEST)
async def add_incident_note(
    incident_id: UUID,
    payload: AddIncidentNoteSchema,
    handler: Injected[AddIncidentNoteHandler],
) -> IncidentNoteDTO:
    return await handler.call(
        add_note_converter(incident_id, payload),
    )


@router.post("/{incident_id}/mitigate")
@raises(
    IncidentNotFoundError,
    InvalidIncidentDataError,
    InvalidIncidentTransitionError,
    ConcurrentIncidentUpdateError,
)
@resolver_context.inject(scope=Scope.REQUEST)
async def mitigate_incident(
    incident_id: UUID,
    payload: MitigateIncidentSchema,
    handler: Injected[MitigateIncidentHandler],
) -> IncidentDTO:
    return await handler.call(
        mitigate_incident_converter(incident_id, payload),
    )


@router.post("/{incident_id}/resolve")
@raises(
    IncidentNotFoundError,
    InvalidIncidentDataError,
    InvalidIncidentTransitionError,
    ConcurrentIncidentUpdateError,
)
@resolver_context.inject(scope=Scope.REQUEST)
async def resolve_incident(
    incident_id: UUID,
    payload: ResolveIncidentSchema,
    handler: Injected[ResolveIncidentHandler],
) -> IncidentDTO:
    return await handler.call(
        resolve_incident_converter(incident_id, payload),
    )


@router.post("/{incident_id}/close")
@raises(
    IncidentNotFoundError,
    InvalidIncidentTransitionError,
    ConcurrentIncidentUpdateError,
)
@resolver_context.inject(scope=Scope.REQUEST)
async def close_incident(
    incident_id: UUID,
    payload: IncidentActionSchema,
    handler: Injected[CloseIncidentHandler],
) -> IncidentDTO:
    return await handler.call(
        close_incident_converter(incident_id, payload),
    )


@router.post("/{incident_id}/reopen")
@raises(
    IncidentNotFoundError,
    InvalidIncidentDataError,
    InvalidIncidentTransitionError,
    ConcurrentIncidentUpdateError,
)
@resolver_context.inject(scope=Scope.REQUEST)
async def reopen_incident(
    incident_id: UUID,
    payload: ReopenIncidentSchema,
    handler: Injected[ReopenIncidentHandler],
) -> IncidentDTO:
    return await handler.call(
        reopen_incident_converter(incident_id, payload),
    )


@router.post("/{incident_id}/duplicate")
@raises(
    IncidentNotFoundError,
    InvalidDuplicateIncidentError,
    InvalidIncidentTransitionError,
    ConcurrentIncidentUpdateError,
)
@resolver_context.inject(scope=Scope.REQUEST)
async def mark_incident_duplicate(
    incident_id: UUID,
    payload: MarkIncidentDuplicateSchema,
    handler: Injected[MarkIncidentDuplicateHandler],
) -> IncidentDTO:
    return await handler.call(
        mark_duplicate_converter(incident_id, payload),
    )


@router.get("/{incident_id}/timeline")
@raises(IncidentNotFoundError)
@resolver_context.inject(scope=Scope.REQUEST)
async def get_incident_timeline(
    incident_id: UUID,
    handler: Injected[GetIncidentTimelineHandler],
) -> list[IncidentEventDTO]:
    return await handler.call(incident_id)
