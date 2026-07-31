from dataclasses import dataclass
from uuid import UUID

from features.incidents.application.dto import IncidentDTO
from features.incidents.application.ports import IIncidentRepository
from shared.contrib.application.use_case import IHandler


@dataclass(frozen=True, slots=True)
class GetIncidentHandler(IHandler):
    repository: IIncidentRepository

    async def call(self, incident_id: UUID) -> IncidentDTO:
        return await self.repository.get(incident_id)
