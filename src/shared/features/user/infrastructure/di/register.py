from diwire import Container, Lifetime, Scope

from shared.features.user.application.ports.repo import IUserRepo
from shared.features.user.infrastructure.adapters.repo import UserRepo
from shared.features.user.infrastructure.dao import UserDAO


def register_dependencies(container: Container) -> None:
    container.add(
        UserDAO,
        scope=Scope.REQUEST,
        lifetime=Lifetime.SCOPED,
    )
    container.add(
        UserRepo,
        provides=IUserRepo,
        scope=Scope.REQUEST,
        lifetime=Lifetime.SCOPED,
    )
