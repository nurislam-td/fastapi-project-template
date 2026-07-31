from dataclasses import dataclass
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from features.incidents.application.dto import IncidentFiltersDTO
from features.incidents.infrastructure.models import Incident


@dataclass(slots=True, eq=False, repr=False)
class IncidentDAO:
    session: AsyncSession

    async def add(self, model: Incident) -> None:
        self.session.add(model)
        await self.session.flush()

    async def save(self, model: Incident) -> None:
        self.session.add(model)
        await self.session.flush()

    async def get(self, incident_id: UUID) -> Incident | None:
        query = select(Incident).where(Incident.id == incident_id)
        return (await self.session.scalars(query)).one_or_none()

    async def find(
        self,
        filters: IncidentFiltersDTO,
    ) -> list[Incident]:
        query = (
            select(Incident)
            .order_by(Incident.reported_at.desc())
            .limit(filters.limit)
            .offset(filters.offset)
        )
        if filters.status is not None:
            query = query.where(Incident.status == filters.status.value)
        if filters.severity is not None:
            query = query.where(Incident.severity == filters.severity.value)
        if filters.priority is not None:
            query = query.where(Incident.priority == filters.priority.value)
        if filters.reporter_id is not None:
            query = query.where(Incident.reporter_id == filters.reporter_id)
        if filters.responder_id is not None:
            query = query.where(Incident.responder_id == filters.responder_id)
        return list((await self.session.scalars(query)).all())
