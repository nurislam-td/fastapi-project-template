from dataclasses import dataclass, replace
from datetime import UTC, datetime

from features.incidents.application.dto import (
    IncidentDTO,
    IncidentEventType,
    IncidentStatus,
    MitigateIncidentDTO,
)
from features.incidents.application.exceptions import (
    InvalidIncidentDataError,
    InvalidIncidentTransitionError,
)
from features.incidents.application.ports import IIncidentRepository
from shared.contrib.application.use_case import IHandler, IUnitOfWork


@dataclass(frozen=True, slots=True)
class MitigateIncidentHandler(IHandler):
    repository: IIncidentRepository
    uow: IUnitOfWork

    async def call(self, dto: MitigateIncidentDTO) -> IncidentDTO:
        if not dto.summary.strip():
            field = "mitigation.summary"
            raise InvalidIncidentDataError(field)

        incident = await self.repository.get(dto.incident_id)
        if incident.status is not IncidentStatus.INVESTIGATING:
            action = "mitigate"
            raise InvalidIncidentTransitionError(
                incident.id,
                incident.status,
                action,
            )

        now = datetime.now(tz=UTC)
        updated = replace(
            incident,
            status=IncidentStatus.MITIGATED,
            mitigated_at=now,
            updated_at=now,
        )
        updated = await self.repository.update(
            updated,
            event_type=IncidentEventType.MITIGATED,
            actor_id=dto.actor_id,
            details={"summary": dto.summary.strip()},
        )
        await self.uow.commit()
        return updated
