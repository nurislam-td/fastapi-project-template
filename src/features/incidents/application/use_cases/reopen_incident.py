from dataclasses import dataclass, replace
from datetime import UTC, datetime

from features.incidents.application.dto import (
    IncidentDTO,
    IncidentEventType,
    IncidentStatus,
    ReopenIncidentDTO,
)
from features.incidents.application.exceptions import (
    InvalidIncidentDataError,
    InvalidIncidentTransitionError,
)
from features.incidents.application.ports import IIncidentRepository
from shared.contrib.application.use_case import IHandler, IUnitOfWork

ALLOWED_STATUSES = frozenset(
    {
        IncidentStatus.RESOLVED,
        IncidentStatus.CLOSED,
    },
)


@dataclass(frozen=True, slots=True)
class ReopenIncidentHandler(IHandler):
    repository: IIncidentRepository
    uow: IUnitOfWork

    async def call(self, dto: ReopenIncidentDTO) -> IncidentDTO:
        if not dto.reason.strip():
            field = "reopening.reason"
            raise InvalidIncidentDataError(field)

        incident = await self.repository.get(dto.incident_id)
        if incident.status not in ALLOWED_STATUSES:
            action = "reopen"
            raise InvalidIncidentTransitionError(
                incident.id,
                incident.status,
                action,
            )

        updated = replace(
            incident,
            status=IncidentStatus.INVESTIGATING,
            mitigated_at=None,
            resolved_at=None,
            closed_at=None,
            resolution=None,
            updated_at=datetime.now(tz=UTC),
        )
        updated = await self.repository.update(
            updated,
            event_type=IncidentEventType.REOPENED,
            actor_id=dto.actor_id,
            details={"reason": dto.reason.strip()},
        )
        await self.uow.commit()
        return updated
