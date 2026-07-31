from typing import Annotated
from uuid import UUID

from pydantic import BaseModel, Field

from features.incidents.application.dto import (
    IncidentPriority,
    IncidentResolutionCode,
    IncidentSeverity,
    IncidentSource,
    IncidentStatus,
)

NonBlankText = Annotated[str, Field(min_length=1)]


class CreateIncidentSchema(BaseModel):
    title: Annotated[str, Field(min_length=1, max_length=200)]
    description: NonBlankText
    severity: IncidentSeverity
    priority: IncidentPriority
    source: IncidentSource
    reporter_id: UUID
    affected_service_ids: list[UUID] = Field(default_factory=list)


class TriageIncidentSchema(BaseModel):
    actor_id: UUID
    severity: IncidentSeverity
    priority: IncidentPriority
    category: Annotated[str, Field(min_length=1, max_length=100)] | None = None


class AssignIncidentSchema(BaseModel):
    actor_id: UUID
    responder_id: UUID | None = None
    response_team_id: UUID | None = None


class IncidentActionSchema(BaseModel):
    actor_id: UUID


class AddIncidentNoteSchema(BaseModel):
    author_id: UUID
    body: NonBlankText


class MitigateIncidentSchema(BaseModel):
    actor_id: UUID
    summary: NonBlankText


class ResolveIncidentSchema(BaseModel):
    actor_id: UUID
    summary: NonBlankText
    code: IncidentResolutionCode


class ReopenIncidentSchema(BaseModel):
    actor_id: UUID
    reason: NonBlankText


class MarkIncidentDuplicateSchema(BaseModel):
    actor_id: UUID
    canonical_incident_id: UUID


class IncidentListQuerySchema(BaseModel):
    status: IncidentStatus | None = None
    severity: IncidentSeverity | None = None
    priority: IncidentPriority | None = None
    reporter_id: UUID | None = None
    responder_id: UUID | None = None
    limit: Annotated[int, Field(ge=1, le=100)] = 50
    offset: Annotated[int, Field(ge=0)] = 0
