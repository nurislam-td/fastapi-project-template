from dataclasses import dataclass
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from features.incidents.infrastructure.models import IncidentEvent


@dataclass(slots=True, eq=False, repr=False)
class IncidentEventDAO:
    session: AsyncSession

    def add(self, model: IncidentEvent) -> None:
        self.session.add(model)

    async def find_by_incident_id(
        self,
        incident_id: UUID,
    ) -> list[IncidentEvent]:
        query = (
            select(IncidentEvent)
            .where(IncidentEvent.incident_id == incident_id)
            .order_by(IncidentEvent.occurred_at, IncidentEvent.id)
        )
        return list((await self.session.scalars(query)).all())
