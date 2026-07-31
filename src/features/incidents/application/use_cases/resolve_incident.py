from dataclasses import dataclass, replace
from datetime import UTC, datetime

from features.incidents.application.dto import (
    IncidentDTO,
    IncidentEventType,
    IncidentResolutionDTO,
    IncidentStatus,
    ResolveIncidentDTO,
)
from features.incidents.application.exceptions import (
    InvalidIncidentDataError,
    InvalidIncidentTransitionError,
)
from features.incidents.application.ports import IIncidentRepository
from shared.contrib.application.use_case import IHandler, IUnitOfWork

ALLOWED_STATUSES = frozenset(
    {
        IncidentStatus.INVESTIGATING,
        IncidentStatus.MITIGATED,
    },
)


@dataclass(frozen=True, slots=True)
class ResolveIncidentHandler(IHandler):
    repository: IIncidentRepository
    uow: IUnitOfWork

    async def call(self, dto: ResolveIncidentDTO) -> IncidentDTO:
        if not dto.summary.strip():
            field = "resolution.summary"
            raise InvalidIncidentDataError(field)

        incident = await self.repository.get(dto.incident_id)
        if incident.status not in ALLOWED_STATUSES:
            action = "resolve"
            raise InvalidIncidentTransitionError(
                incident.id,
                incident.status,
                action,
            )

        now = datetime.now(tz=UTC)
        updated = replace(
            incident,
            status=IncidentStatus.RESOLVED,
            resolution=IncidentResolutionDTO(
                summary=dto.summary.strip(),
                code=dto.code,
            ),
            resolved_at=now,
            updated_at=now,
        )
        updated = await self.repository.update(
            updated,
            event_type=IncidentEventType.RESOLVED,
            actor_id=dto.actor_id,
            details={
                "summary": dto.summary.strip(),
                "code": dto.code.value,
            },
        )
        await self.uow.commit()
        return updated
