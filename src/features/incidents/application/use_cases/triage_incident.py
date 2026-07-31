from dataclasses import dataclass, replace
from datetime import UTC, datetime

from features.incidents.application.dto import (
    IncidentDTO,
    IncidentEventType,
    IncidentStatus,
    TriageIncidentDTO,
)
from features.incidents.application.exceptions import (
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
class TriageIncidentHandler(IHandler):
    repository: IIncidentRepository
    uow: IUnitOfWork

    async def call(self, dto: TriageIncidentDTO) -> IncidentDTO:
        incident = await self.repository.get(dto.incident_id)
        if incident.status not in ALLOWED_STATUSES:
            action = "triage"
            raise InvalidIncidentTransitionError(
                incident.id,
                incident.status,
                action,
            )

        status = (
            IncidentStatus.TRIAGED
            if incident.status is IncidentStatus.REPORTED
            else incident.status
        )
        updated = replace(
            incident,
            status=status,
            severity=dto.severity,
            priority=dto.priority,
            category=dto.category,
            updated_at=datetime.now(tz=UTC),
        )
        updated = await self.repository.update(
            updated,
            event_type=IncidentEventType.TRIAGED,
            actor_id=dto.actor_id,
            details={
                "severity": dto.severity.value,
                "priority": dto.priority.value,
                "category": dto.category,
            },
        )
        await self.uow.commit()
        return updated
