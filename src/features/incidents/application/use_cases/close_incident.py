from dataclasses import dataclass, replace
from datetime import UTC, datetime

from features.incidents.application.dto import (
    CloseIncidentDTO,
    IncidentDTO,
    IncidentEventType,
    IncidentStatus,
)
from features.incidents.application.exceptions import (
    InvalidIncidentTransitionError,
)
from features.incidents.application.ports import IIncidentRepository
from shared.contrib.application.use_case import IHandler, IUnitOfWork


@dataclass(frozen=True, slots=True)
class CloseIncidentHandler(IHandler):
    repository: IIncidentRepository
    uow: IUnitOfWork

    async def call(self, dto: CloseIncidentDTO) -> IncidentDTO:
        incident = await self.repository.get(dto.incident_id)
        if incident.status is not IncidentStatus.RESOLVED:
            action = "close"
            raise InvalidIncidentTransitionError(
                incident.id,
                incident.status,
                action,
            )

        now = datetime.now(tz=UTC)
        updated = replace(
            incident,
            status=IncidentStatus.CLOSED,
            closed_at=now,
            updated_at=now,
        )
        updated = await self.repository.update(
            updated,
            event_type=IncidentEventType.CLOSED,
            actor_id=dto.actor_id,
            details={},
        )
        await self.uow.commit()
        return updated
