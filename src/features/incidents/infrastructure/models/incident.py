from datetime import datetime
from uuid import UUID, uuid4

import sqlalchemy as sa
from sqlalchemy.orm import Mapped, mapped_column

from shared.contrib.infrastructure.models import BaseModel, TimedBaseModel
from shared.contrib.utils.types import JSONObject


def generate_incident_number() -> str:
    return f"INC-{uuid4().hex[:12].upper()}"


class Incident(TimedBaseModel):
    __tablename__ = "incident"
    __table_args__ = (
        sa.CheckConstraint(
            "status IN ('reported', 'triaged', 'investigating', 'mitigated', "
            "'resolved', 'closed', 'duplicate')",
            name="status_values",
        ),
        sa.CheckConstraint(
            "severity IN ('critical', 'high', 'medium', 'low')",
            name="severity_values",
        ),
        sa.CheckConstraint(
            "priority IN ('urgent', 'high', 'normal', 'low')",
            name="priority_values",
        ),
    )

    id: Mapped[UUID] = mapped_column(
        sa.Uuid,
        primary_key=True,
        server_default=sa.func.uuidv7(),
    )
    number: Mapped[str] = mapped_column(
        sa.String(17),
        unique=True,
        index=True,
        default=generate_incident_number,
    )
    title: Mapped[str] = mapped_column(sa.String(200))
    description: Mapped[str] = mapped_column(sa.Text)
    status: Mapped[str] = mapped_column(sa.String(20), index=True)
    severity: Mapped[str] = mapped_column(sa.String(10), index=True)
    priority: Mapped[str] = mapped_column(sa.String(10), index=True)
    source: Mapped[str] = mapped_column(sa.String(20))
    reporter_id: Mapped[UUID] = mapped_column(sa.Uuid, index=True)
    responder_id: Mapped[UUID | None] = mapped_column(sa.Uuid, index=True)
    response_team_id: Mapped[UUID | None] = mapped_column(sa.Uuid, index=True)
    category: Mapped[str | None] = mapped_column(sa.String(100))
    acknowledged_at: Mapped[datetime | None] = mapped_column(
        sa.DateTime(timezone=True),
    )
    mitigated_at: Mapped[datetime | None] = mapped_column(
        sa.DateTime(timezone=True),
    )
    resolved_at: Mapped[datetime | None] = mapped_column(
        sa.DateTime(timezone=True),
    )
    closed_at: Mapped[datetime | None] = mapped_column(
        sa.DateTime(timezone=True),
    )
    resolution_summary: Mapped[str | None] = mapped_column(sa.Text)
    resolution_code: Mapped[str | None] = mapped_column(sa.String(20))
    duplicate_of_id: Mapped[UUID | None] = mapped_column(
        sa.ForeignKey("incident.id"),
        index=True,
    )
    reported_at: Mapped[datetime] = mapped_column(
        sa.DateTime(timezone=True),
        index=True,
    )
    version: Mapped[int] = mapped_column(default=1, nullable=False)

    __mapper_args__: dict[str, object] = {  # noqa: RUF012
        "version_id_col": version,
    }


class IncidentAffectedService(BaseModel):
    __tablename__ = "incident_affected_service"
    __table_args__ = (
        sa.UniqueConstraint(
            "incident_id",
            "service_id",
        ),
    )

    incident_id: Mapped[UUID] = mapped_column(
        sa.ForeignKey("incident.id", ondelete="CASCADE"),
        index=True,
    )
    service_id: Mapped[UUID] = mapped_column(sa.Uuid, index=True)


class IncidentNote(BaseModel):
    __tablename__ = "incident_note"

    incident_id: Mapped[UUID] = mapped_column(
        sa.ForeignKey("incident.id", ondelete="CASCADE"),
        index=True,
    )
    author_id: Mapped[UUID] = mapped_column(sa.Uuid, index=True)
    body: Mapped[str] = mapped_column(sa.Text)
    created_at: Mapped[datetime] = mapped_column(
        sa.DateTime(timezone=True),
        server_default=sa.func.now(),
        index=True,
    )


class IncidentEvent(BaseModel):
    __tablename__ = "incident_event"

    incident_id: Mapped[UUID] = mapped_column(
        sa.ForeignKey("incident.id", ondelete="CASCADE"),
        index=True,
    )
    event_type: Mapped[str] = mapped_column(sa.String(40), index=True)
    actor_id: Mapped[UUID] = mapped_column(sa.Uuid, index=True)
    details: Mapped[JSONObject] = mapped_column(sa.JSON, default=dict)
    occurred_at: Mapped[datetime] = mapped_column(
        sa.DateTime(timezone=True),
        server_default=sa.func.now(),
        index=True,
    )
