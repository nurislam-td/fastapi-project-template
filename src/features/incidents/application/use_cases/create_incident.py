from dataclasses import dataclass

from features.incidents.application.dto import (
    CreateIncidentDTO,
    IncidentDTO,
    IncidentEventType,
)
from features.incidents.application.exceptions import InvalidIncidentDataError
from features.incidents.application.ports import IIncidentRepository
from shared.contrib.application.use_case import IHandler, IUnitOfWork


def _ensure_not_blank(value: str, field: str) -> None:
    if not value.strip():
        raise InvalidIncidentDataError(field)


@dataclass(frozen=True, slots=True)
class CreateIncidentHandler(IHandler):
    repository: IIncidentRepository
    uow: IUnitOfWork

    async def call(self, dto: CreateIncidentDTO) -> IncidentDTO:
        _ensure_not_blank(dto.title, "title")
        _ensure_not_blank(dto.description, "description")

        incident = await self.repository.create(
            dto,
            event_type=IncidentEventType.REPORTED,
        )
        await self.uow.commit()
        return incident
