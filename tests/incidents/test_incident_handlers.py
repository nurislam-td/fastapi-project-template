# ruff: noqa: PT009, PT027

import unittest
from dataclasses import dataclass, field, replace
from datetime import UTC, datetime
from uuid import UUID, uuid4

from features.incidents.application.dto import (
    AcknowledgeIncidentDTO,
    AddIncidentNoteDTO,
    AssignIncidentDTO,
    CloseIncidentDTO,
    CreateIncidentDTO,
    IncidentDTO,
    IncidentEventDTO,
    IncidentEventType,
    IncidentFiltersDTO,
    IncidentNoteDTO,
    IncidentPriority,
    IncidentResolutionCode,
    IncidentSeverity,
    IncidentSource,
    IncidentStatus,
    MarkIncidentDuplicateDTO,
    MitigateIncidentDTO,
    ReopenIncidentDTO,
    ResolveIncidentDTO,
    StartIncidentInvestigationDTO,
    TriageIncidentDTO,
)
from features.incidents.application.exceptions import (
    InvalidDuplicateIncidentError,
    InvalidIncidentAssignmentError,
    InvalidIncidentTransitionError,
)
from features.incidents.application.use_cases import (
    AcknowledgeIncidentHandler,
    AddIncidentNoteHandler,
    AssignIncidentHandler,
    CloseIncidentHandler,
    CreateIncidentHandler,
    MarkIncidentDuplicateHandler,
    MitigateIncidentHandler,
    ReopenIncidentHandler,
    ResolveIncidentHandler,
    StartIncidentInvestigationHandler,
    TriageIncidentHandler,
)


@dataclass(slots=True)
class FakeUnitOfWork:
    commit_count: int = 0

    async def commit(self) -> None:
        self.commit_count += 1


@dataclass(slots=True)
class FakeIncidentRepository:
    incidents: dict[UUID, IncidentDTO] = field(default_factory=dict)
    events: list[IncidentEventDTO] = field(default_factory=list)

    async def create(
        self,
        dto: CreateIncidentDTO,
        event_type: IncidentEventType,
    ) -> IncidentDTO:
        now = datetime.now(tz=UTC)
        incident_id = uuid4()
        incident = IncidentDTO(
            id=incident_id,
            number=f"INC-{incident_id.hex[:12].upper()}",
            title=dto.title,
            description=dto.description,
            status=IncidentStatus.REPORTED,
            severity=dto.severity,
            priority=dto.priority,
            source=dto.source,
            reporter_id=dto.reporter_id,
            responder_id=None,
            response_team_id=None,
            affected_service_ids=dto.affected_service_ids,
            category=None,
            acknowledged_at=None,
            mitigated_at=None,
            resolved_at=None,
            closed_at=None,
            resolution=None,
            duplicate_of_id=None,
            reported_at=now,
            created_at=now,
            updated_at=now,
            version=1,
        )
        self.incidents[incident.id] = incident
        self.events.append(
            IncidentEventDTO(
                id=uuid4(),
                incident_id=incident.id,
                event_type=event_type,
                actor_id=dto.reporter_id,
                details={},
                occurred_at=now,
            ),
        )
        return incident

    async def get(self, incident_id: UUID) -> IncidentDTO:
        return self.incidents[incident_id]

    async def find(self, filters: IncidentFiltersDTO) -> list[IncidentDTO]:
        del filters
        return list(self.incidents.values())

    async def update(
        self,
        incident: IncidentDTO,
        *,
        event_type: IncidentEventType,
        actor_id: UUID,
        details: dict[str, object],
    ) -> IncidentDTO:
        updated = replace(incident, version=incident.version + 1)
        self.incidents[incident.id] = updated
        self.events.append(
            IncidentEventDTO(
                id=uuid4(),
                incident_id=incident.id,
                event_type=event_type,
                actor_id=actor_id,
                details=details,
                occurred_at=incident.updated_at,
            ),
        )
        return updated

    async def add_note(
        self,
        incident: IncidentDTO,
        *,
        author_id: UUID,
        body: str,
    ) -> IncidentNoteDTO:
        now = datetime.now(tz=UTC)
        note = IncidentNoteDTO(
            id=uuid4(),
            incident_id=incident.id,
            author_id=author_id,
            body=body,
            created_at=now,
        )
        self.events.append(
            IncidentEventDTO(
                id=uuid4(),
                incident_id=incident.id,
                event_type=IncidentEventType.NOTE_ADDED,
                actor_id=author_id,
                details={"note_id": str(note.id), "body": body},
                occurred_at=now,
            ),
        )
        return note

    async def list_events(self, incident_id: UUID) -> list[IncidentEventDTO]:
        return [event for event in self.events if event.incident_id == incident_id]


class IncidentHandlersTestCase(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self) -> None:
        self.repository = FakeIncidentRepository()
        self.uow = FakeUnitOfWork()
        self.create_handler = CreateIncidentHandler(self.repository, self.uow)
        self.triage_handler = TriageIncidentHandler(self.repository, self.uow)
        self.assign_handler = AssignIncidentHandler(self.repository, self.uow)
        self.acknowledge_handler = AcknowledgeIncidentHandler(
            self.repository,
            self.uow,
        )
        self.start_investigation_handler = StartIncidentInvestigationHandler(
            self.repository,
            self.uow,
        )
        self.add_note_handler = AddIncidentNoteHandler(
            self.repository,
            self.uow,
        )
        self.mitigate_handler = MitigateIncidentHandler(
            self.repository,
            self.uow,
        )
        self.resolve_handler = ResolveIncidentHandler(
            self.repository,
            self.uow,
        )
        self.close_handler = CloseIncidentHandler(self.repository, self.uow)
        self.reopen_handler = ReopenIncidentHandler(self.repository, self.uow)
        self.mark_duplicate_handler = MarkIncidentDuplicateHandler(
            self.repository,
            self.uow,
        )
        self.actor_id = uuid4()

    async def create_incident(self) -> IncidentDTO:
        return await self.create_handler.call(
            CreateIncidentDTO(
                title="API unavailable",
                description="Public API returns errors",
                severity=IncidentSeverity.HIGH,
                priority=IncidentPriority.URGENT,
                source=IncidentSource.MONITORING,
                reporter_id=self.actor_id,
            ),
        )

    async def test_full_incident_lifecycle(self) -> None:
        incident = await self.create_incident()
        incident = await self.triage_handler.call(
            TriageIncidentDTO(
                incident_id=incident.id,
                actor_id=self.actor_id,
                severity=IncidentSeverity.CRITICAL,
                priority=IncidentPriority.URGENT,
                category="availability",
            ),
        )
        incident = await self.assign_handler.call(
            AssignIncidentDTO(
                incident_id=incident.id,
                actor_id=self.actor_id,
                responder_id=self.actor_id,
            ),
        )
        incident = await self.acknowledge_handler.call(
            AcknowledgeIncidentDTO(incident.id, self.actor_id),
        )
        incident = await self.start_investigation_handler.call(
            StartIncidentInvestigationDTO(incident.id, self.actor_id),
        )
        incident = await self.add_note_handler.call(
            AddIncidentNoteDTO(
                incident_id=incident.id,
                author_id=self.actor_id,
                body="Database saturation confirmed",
            ),
        )
        self.assertEqual(incident.body, "Database saturation confirmed")
        current = await self.repository.get(incident.incident_id)
        current = await self.mitigate_handler.call(
            MitigateIncidentDTO(
                incident_id=current.id,
                actor_id=self.actor_id,
                summary="Traffic shifted to standby",
            ),
        )
        current = await self.resolve_handler.call(
            ResolveIncidentDTO(
                incident_id=current.id,
                actor_id=self.actor_id,
                summary="Database capacity increased",
                code=IncidentResolutionCode.FIXED,
            ),
        )
        current = await self.close_handler.call(
            CloseIncidentDTO(current.id, self.actor_id),
        )
        self.assertEqual(current.status, IncidentStatus.CLOSED)

        current = await self.reopen_handler.call(
            ReopenIncidentDTO(
                incident_id=current.id,
                actor_id=self.actor_id,
                reason="Errors returned",
            ),
        )

        self.assertEqual(current.status, IncidentStatus.INVESTIGATING)
        self.assertIsNone(current.resolution)
        self.assertIsNone(current.closed_at)
        self.assertEqual(self.uow.commit_count, 10)

    async def test_incident_cannot_close_before_resolution(self) -> None:
        incident = await self.create_incident()

        with self.assertRaises(InvalidIncidentTransitionError):
            await self.close_handler.call(
                CloseIncidentDTO(incident.id, self.actor_id),
            )

    async def test_acknowledgement_requires_assignment(self) -> None:
        incident = await self.create_incident()

        with self.assertRaises(InvalidIncidentAssignmentError):
            await self.acknowledge_handler.call(
                AcknowledgeIncidentDTO(incident.id, self.actor_id),
            )

    async def test_incident_cannot_be_its_own_duplicate(self) -> None:
        incident = await self.create_incident()

        with self.assertRaises(InvalidDuplicateIncidentError):
            await self.mark_duplicate_handler.call(
                MarkIncidentDuplicateDTO(
                    incident_id=incident.id,
                    actor_id=self.actor_id,
                    canonical_incident_id=incident.id,
                ),
            )


if __name__ == "__main__":
    unittest.main()
