from typing import Protocol
from uuid import UUID

from features.incidents.application.dto import (
    CreateIncidentDTO,
    IncidentDTO,
    IncidentEventDTO,
    IncidentEventType,
    IncidentFiltersDTO,
    IncidentNoteDTO,
)


class IIncidentRepository(Protocol):
    async def create(
        self,
        dto: CreateIncidentDTO,
        event_type: IncidentEventType,
    ) -> IncidentDTO: ...

    async def get(self, incident_id: UUID) -> IncidentDTO: ...

    async def find(self, filters: IncidentFiltersDTO) -> list[IncidentDTO]: ...

    async def update(
        self,
        incident: IncidentDTO,
        *,
        event_type: IncidentEventType,
        actor_id: UUID,
        details: dict[str, object],
    ) -> IncidentDTO: ...

    async def add_note(
        self,
        incident: IncidentDTO,
        *,
        author_id: UUID,
        body: str,
    ) -> IncidentNoteDTO: ...

    async def list_events(self, incident_id: UUID) -> list[IncidentEventDTO]: ...
