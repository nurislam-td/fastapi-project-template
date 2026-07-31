from collections.abc import Iterable
from dataclasses import dataclass
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from features.incidents.infrastructure.models import IncidentAffectedService


@dataclass(slots=True, eq=False, repr=False)
class IncidentAffectedServiceDAO:
    session: AsyncSession

    def add_many(
        self,
        incident_id: UUID,
        service_ids: Iterable[UUID],
    ) -> None:
        self.session.add_all(
            IncidentAffectedService(
                incident_id=incident_id,
                service_id=service_id,
            )
            for service_id in dict.fromkeys(service_ids)
        )

    async def find_by_incident_ids(
        self,
        incident_ids: Iterable[UUID],
    ) -> dict[UUID, tuple[UUID, ...]]:
        ids = tuple(incident_ids)
        if not ids:
            return {}

        query = (
            select(
                IncidentAffectedService.incident_id,
                IncidentAffectedService.service_id,
            )
            .where(IncidentAffectedService.incident_id.in_(ids))
            .order_by(IncidentAffectedService.incident_id)
        )
        result: dict[UUID, list[UUID]] = {}
        for incident_id, service_id in (await self.session.execute(query)).tuples():
            result.setdefault(incident_id, []).append(service_id)
        return {
            incident_id: tuple(service_ids)
            for incident_id, service_ids in result.items()
        }
