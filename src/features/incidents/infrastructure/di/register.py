from diwire import Container, Lifetime, Scope

from features.incidents.application.ports import IIncidentRepository
from features.incidents.infrastructure.adapters import IncidentRepository
from features.incidents.infrastructure.dao import (
    IncidentAffectedServiceDAO,
    IncidentDAO,
    IncidentEventDAO,
    IncidentNoteDAO,
)


def register_dependencies(container: Container) -> None:
    for dao in (
        IncidentDAO,
        IncidentAffectedServiceDAO,
        IncidentEventDAO,
        IncidentNoteDAO,
    ):
        container.add(
            dao,
            scope=Scope.REQUEST,
            lifetime=Lifetime.SCOPED,
        )
    container.add(
        IncidentRepository,
        provides=IIncidentRepository,
        scope=Scope.REQUEST,
        lifetime=Lifetime.SCOPED,
    )
