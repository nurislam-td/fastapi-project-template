from dataclasses import dataclass

from features.incidents.application.dto import IncidentDTO, IncidentFiltersDTO
from features.incidents.application.ports import IIncidentRepository
from shared.contrib.application.use_case import IHandler


@dataclass(frozen=True, slots=True)
class ListIncidentsHandler(IHandler):
    repository: IIncidentRepository

    async def call(self, filters: IncidentFiltersDTO) -> list[IncidentDTO]:
        return await self.repository.find(filters)
