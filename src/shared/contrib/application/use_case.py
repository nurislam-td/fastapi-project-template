from dataclasses import dataclass
from typing import Any, Protocol, dataclass_transform


@dataclass_transform(eq_default=False, frozen_default=True)
def interactor[T](cls: type[T]) -> type[T]:
    return dataclass(
        frozen=True,
        slots=True,
        repr=False,
        eq=False,
        match_args=False,
    )(cls)


class IUnitOfWork(Protocol):
    async def commit(self) -> None: ...


class IHandler(Protocol):
    uow: IUnitOfWork

    async def call(self, *args, **kwargs) -> Any: ...  # noqa: ANN002, ANN003, ANN401
