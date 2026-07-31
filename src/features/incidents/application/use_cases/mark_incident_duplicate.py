from dataclasses import dataclass, replace
from datetime import UTC, datetime

from features.incidents.application.dto import (
    IncidentDTO,
    IncidentEventType,
    IncidentStatus,
    MarkIncidentDuplicateDTO,
)
from features.incidents.application.exceptions import (
    InvalidDuplicateIncidentError,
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
class MarkIncidentDuplicateHandler(IHandler):
    repository: IIncidentRepository
    uow: IUnitOfWork

    async def call(self, dto: MarkIncidentDuplicateDTO) -> IncidentDTO:
        incident = await self.repository.get(dto.incident_id)
        if incident.status not in ALLOWED_STATUSES:
            action = "mark as duplicate"
            raise InvalidIncidentTransitionError(
                incident.id,
                incident.status,
                action,
            )

        canonical = await self.repository.get(dto.canonical_incident_id)
        if incident.id == canonical.id or canonical.status is IncidentStatus.DUPLICATE:
            raise InvalidDuplicateIncidentError(
                incident.id,
                canonical.id,
            )

        updated = replace(
            incident,
            status=IncidentStatus.DUPLICATE,
            duplicate_of_id=canonical.id,
            updated_at=datetime.now(tz=UTC),
        )
        updated = await self.repository.update(
            updated,
            event_type=IncidentEventType.MARKED_DUPLICATE,
            actor_id=dto.actor_id,
            details={"canonical_incident_id": str(canonical.id)},
        )
        await self.uow.commit()
        return updated
