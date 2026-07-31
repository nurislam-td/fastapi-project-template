from dataclasses import dataclass, replace
from datetime import UTC, datetime

from features.incidents.application.dto import (
    AcknowledgeIncidentDTO,
    IncidentDTO,
    IncidentEventType,
    IncidentStatus,
)
from features.incidents.application.exceptions import (
    InvalidIncidentAssignmentError,
    InvalidIncidentTransitionError,
)
from features.incidents.application.ports import IIncidentRepository
from shared.contrib.application.use_case import IHandler, IUnitOfWork

ALLOWED_STATUSES = frozenset(
    {
        IncidentStatus.REPORTED,
        IncidentStatus.TRIAGED,
        IncidentStatus.INVESTIGATING,
        IncidentStatus.MITIGATED,
    },
)


@dataclass(frozen=True, slots=True)
class AcknowledgeIncidentHandler(IHandler):
    repository: IIncidentRepository
    uow: IUnitOfWork

    async def call(self, dto: AcknowledgeIncidentDTO) -> IncidentDTO:
        incident = await self.repository.get(dto.incident_id)
        if incident.status not in ALLOWED_STATUSES:
            action = "acknowledge"
            raise InvalidIncidentTransitionError(
                incident.id,
                incident.status,
                action,
            )
        if incident.responder_id is None and incident.response_team_id is None:
            raise InvalidIncidentAssignmentError

        now = datetime.now(tz=UTC)
        updated = replace(
            incident,
            acknowledged_at=now,
            updated_at=now,
        )
        updated = await self.repository.update(
            updated,
            event_type=IncidentEventType.ACKNOWLEDGED,
            actor_id=dto.actor_id,
            details={},
        )
        await self.uow.commit()
        return updated
