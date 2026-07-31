from dataclasses import dataclass
from uuid import UUID

from features.incidents.application.dto import IncidentEventDTO
from features.incidents.application.ports import IIncidentRepository
from shared.contrib.application.use_case import IHandler


@dataclass(frozen=True, slots=True)
class GetIncidentTimelineHandler(IHandler):
    repository: IIncidentRepository

    async def call(self, incident_id: UUID) -> list[IncidentEventDTO]:
        await self.repository.get(incident_id)
        return await self.repository.list_events(incident_id)
