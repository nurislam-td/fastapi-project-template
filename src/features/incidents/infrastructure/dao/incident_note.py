from dataclasses import dataclass

from sqlalchemy.ext.asyncio import AsyncSession

from features.incidents.infrastructure.models import IncidentNote


@dataclass(slots=True, eq=False, repr=False)
class IncidentNoteDAO:
    session: AsyncSession

    async def add(self, model: IncidentNote) -> None:
        self.session.add(model)
        await self.session.flush()
