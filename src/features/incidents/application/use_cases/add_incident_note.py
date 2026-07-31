from dataclasses import dataclass

from features.incidents.application.dto import (
    AddIncidentNoteDTO,
    IncidentNoteDTO,
    IncidentStatus,
)
from features.incidents.application.exceptions import (
    InvalidIncidentDataError,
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
        IncidentStatus.RESOLVED,
    },
)


@dataclass(frozen=True, slots=True)
class AddIncidentNoteHandler(IHandler):
    repository: IIncidentRepository
    uow: IUnitOfWork

    async def call(self, dto: AddIncidentNoteDTO) -> IncidentNoteDTO:
        if not dto.body.strip():
            field = "note.body"
            raise InvalidIncidentDataError(field)

        incident = await self.repository.get(dto.incident_id)
        if incident.status not in ALLOWED_STATUSES:
            action = "add a note to"
            raise InvalidIncidentTransitionError(
                incident.id,
                incident.status,
                action,
            )

        note = await self.repository.add_note(
            incident,
            author_id=dto.author_id,
            body=dto.body.strip(),
        )
        await self.uow.commit()
        return note
