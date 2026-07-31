from dataclasses import dataclass
from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy.orm.exc import StaleDataError

from features.incidents.application.dto import (
    CreateIncidentDTO,
    IncidentDTO,
    IncidentEventDTO,
    IncidentEventType,
    IncidentFiltersDTO,
    IncidentNoteDTO,
)
from features.incidents.application.exceptions import (
    ConcurrentIncidentUpdateError,
    IncidentNotFoundError,
)
from features.incidents.application.ports import IIncidentRepository
from features.incidents.infrastructure.converters.dto_to_model.incident import (
    create_incident_event_model,
    create_incident_model,
    create_incident_note_model,
    update_incident_model,
)
from features.incidents.infrastructure.converters.model_to_dto.incident import (
    incident_converter,
    incident_event_converter,
    incident_note_converter,
)
from features.incidents.infrastructure.dao import (
    IncidentAffectedServiceDAO,
    IncidentDAO,
    IncidentEventDAO,
    IncidentNoteDAO,
)
from features.incidents.infrastructure.models import Incident


@dataclass(slots=True, eq=False, repr=False)
class IncidentRepository(IIncidentRepository):
    incidents: IncidentDAO
    affected_services: IncidentAffectedServiceDAO
    events: IncidentEventDAO
    notes: IncidentNoteDAO

    async def create(
        self,
        dto: CreateIncidentDTO,
        event_type: IncidentEventType,
    ) -> IncidentDTO:
        now = datetime.now(tz=UTC)
        affected_service_ids = tuple(dict.fromkeys(dto.affected_service_ids))
        model = create_incident_model(dto, now)
        await self.incidents.add(model)
        self.affected_services.add_many(model.id, affected_service_ids)
        self.events.add(
            create_incident_event_model(
                incident_id=model.id,
                event_type=event_type,
                actor_id=dto.reporter_id,
                details={},
                occurred_at=now,
            )
        )
        return incident_converter(model, affected_service_ids)

    async def get(self, incident_id: UUID) -> IncidentDTO:
        model = await self._get_model(incident_id)
        affected_service_ids = await self._get_affected_service_ids(incident_id)
        return incident_converter(model, affected_service_ids)

    async def find(self, filters: IncidentFiltersDTO) -> list[IncidentDTO]:
        models = await self.incidents.find(filters)
        affected_service_ids = await self.affected_services.find_by_incident_ids(
            model.id for model in models
        )
        return [
            incident_converter(
                model,
                affected_service_ids.get(model.id, ()),
            )
            for model in models
        ]

    async def update(
        self,
        incident: IncidentDTO,
        *,
        event_type: IncidentEventType,
        actor_id: UUID,
        details: dict[str, object],
    ) -> IncidentDTO:
        model = await self._get_model(incident.id)
        if model.version != incident.version:
            raise ConcurrentIncidentUpdateError(incident.id)
        model = update_incident_model(model, incident)
        try:
            await self.incidents.save(model)
        except StaleDataError as error:
            raise ConcurrentIncidentUpdateError(incident.id) from error
        self.events.add(
            create_incident_event_model(
                incident_id=model.id,
                event_type=event_type,
                actor_id=actor_id,
                details=details,
                occurred_at=incident.updated_at,
            )
        )
        return incident_converter(model, incident.affected_service_ids)

    async def add_note(
        self,
        incident: IncidentDTO,
        *,
        author_id: UUID,
        body: str,
    ) -> IncidentNoteDTO:
        now = datetime.now(tz=UTC)
        note = create_incident_note_model(
            incident_id=incident.id,
            author_id=author_id,
            body=body,
            created_at=now,
        )
        await self.notes.add(note)
        self.events.add(
            create_incident_event_model(
                incident_id=incident.id,
                event_type=IncidentEventType.NOTE_ADDED,
                actor_id=author_id,
                details={"note_id": str(note.id), "body": body},
                occurred_at=now,
            )
        )
        return incident_note_converter(note)

    async def list_events(self, incident_id: UUID) -> list[IncidentEventDTO]:
        models = await self.events.find_by_incident_id(incident_id)
        return [incident_event_converter(model) for model in models]

    async def _get_model(self, incident_id: UUID) -> Incident:
        model = await self.incidents.get(incident_id)
        if model is None:
            raise IncidentNotFoundError(incident_id)
        return model

    async def _get_affected_service_ids(
        self,
        incident_id: UUID,
    ) -> tuple[UUID, ...]:
        service_ids = await self.affected_services.find_by_incident_ids(
            (incident_id,),
        )
        return service_ids.get(incident_id, ())
