from dataclasses import dataclass, replace
from datetime import UTC, datetime

from features.incidents.application.dto import (
    IncidentDTO,
    IncidentEventType,
    IncidentStatus,
    StartIncidentInvestigationDTO,
)
from features.incidents.application.exceptions import (
    InvalidIncidentTransitionError,
)
from features.incidents.application.ports import IIncidentRepository
from shared.contrib.application.use_case import IHandler, IUnitOfWork


@dataclass(frozen=True, slots=True)
class StartIncidentInvestigationHandler(IHandler):
    repository: IIncidentRepository
    uow: IUnitOfWork

    async def call(self, dto: StartIncidentInvestigationDTO) -> IncidentDTO:
        incident = await self.repository.get(dto.incident_id)
        if incident.status is not IncidentStatus.TRIAGED:
            action = "start investigation of"
            raise InvalidIncidentTransitionError(
                incident.id,
                incident.status,
                action,
            )

        updated = replace(
            incident,
            status=IncidentStatus.INVESTIGATING,
            updated_at=datetime.now(tz=UTC),
        )
        updated = await self.repository.update(
            updated,
            event_type=IncidentEventType.INVESTIGATION_STARTED,
            actor_id=dto.actor_id,
            details={},
        )
        await self.uow.commit()
        return updated
