# ruff: noqa: S101

from datetime import UTC, datetime
from uuid import uuid4

from features.incidents.application.dto import (
    CreateIncidentDTO,
    IncidentDTO,
    IncidentPriority,
    IncidentResolutionCode,
    IncidentResolutionDTO,
    IncidentSeverity,
    IncidentSource,
    IncidentStatus,
)
from features.incidents.infrastructure.converters.dto_to_model.incident import (
    create_incident_model,
    update_incident_model,
)


def test_create_incident_model() -> None:
    now = datetime(2026, 7, 25, tzinfo=UTC)
    reporter_id = uuid4()
    dto = CreateIncidentDTO(
        title="  API unavailable  ",
        description="  Public API returns errors  ",
        severity=IncidentSeverity.HIGH,
        priority=IncidentPriority.URGENT,
        source=IncidentSource.MONITORING,
        reporter_id=reporter_id,
    )

    model = create_incident_model(dto, now)

    assert model.title == "API unavailable"
    assert model.description == "Public API returns errors"
    assert model.status == IncidentStatus.REPORTED.value
    assert model.severity == IncidentSeverity.HIGH.value
    assert model.priority == IncidentPriority.URGENT.value
    assert model.source == IncidentSource.MONITORING.value
    assert model.reporter_id == reporter_id
    assert model.reported_at == now


def test_update_incident_model_preserves_orm_identity() -> None:
    now = datetime(2026, 7, 25, tzinfo=UTC)
    incident_id = uuid4()
    reporter_id = uuid4()
    responder_id = uuid4()
    model = create_incident_model(
        CreateIncidentDTO(
            title="API unavailable",
            description="Public API returns errors",
            severity=IncidentSeverity.HIGH,
            priority=IncidentPriority.URGENT,
            source=IncidentSource.MONITORING,
            reporter_id=reporter_id,
        ),
        now,
    )
    dto = IncidentDTO(
        id=incident_id,
        number="INC-000001",
        title=model.title,
        description=model.description,
        status=IncidentStatus.RESOLVED,
        severity=IncidentSeverity.CRITICAL,
        priority=IncidentPriority.URGENT,
        source=IncidentSource.MONITORING,
        reporter_id=reporter_id,
        responder_id=responder_id,
        response_team_id=None,
        affected_service_ids=(),
        category="availability",
        acknowledged_at=now,
        mitigated_at=now,
        resolved_at=now,
        closed_at=None,
        resolution=IncidentResolutionDTO(
            summary="Capacity increased",
            code=IncidentResolutionCode.FIXED,
        ),
        duplicate_of_id=None,
        reported_at=now,
        created_at=now,
        updated_at=now,
        version=2,
    )

    updated = update_incident_model(model, dto)

    assert updated is model
    assert model.status == IncidentStatus.RESOLVED.value
    assert model.severity == IncidentSeverity.CRITICAL.value
    assert model.responder_id == responder_id
    assert model.category == "availability"
    assert model.resolution_summary == "Capacity increased"
    assert model.resolution_code == IncidentResolutionCode.FIXED.value
