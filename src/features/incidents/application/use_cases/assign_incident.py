from dataclasses import dataclass, replace
from datetime import UTC, datetime

from features.incidents.application.dto import (
    AssignIncidentDTO,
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
class AssignIncidentHandler(IHandler):
    repository: IIncidentRepository
    uow: IUnitOfWork

    async def call(self, dto: AssignIncidentDTO) -> IncidentDTO:
        if dto.responder_id is None and dto.response_team_id is None:
            raise InvalidIncidentAssignmentError

        incident = await self.repository.get(dto.incident_id)
        if incident.status not in ALLOWED_STATUSES:
            action = "assign"
            raise InvalidIncidentTransitionError(
                incident.id,
                incident.status,
                action,
            )

        updated = replace(
            incident,
            responder_id=dto.responder_id,
            response_team_id=dto.response_team_id,
            updated_at=datetime.now(tz=UTC),
        )
        updated = await self.repository.update(
            updated,
            event_type=IncidentEventType.ASSIGNED,
            actor_id=dto.actor_id,
            details={
                "responder_id": (str(dto.responder_id) if dto.responder_id else None),
                "response_team_id": (
                    str(dto.response_team_id) if dto.response_team_id else None
                ),
            },
        )
        await self.uow.commit()
        return updated
