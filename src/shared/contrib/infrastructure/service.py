from dataclasses import dataclass
from typing import dataclass_transform


@dataclass_transform(eq_default=False, frozen_default=True)
def frozen_service[T](cls: type[T]) -> type[T]:
    return dataclass(
        frozen=True,
        slots=True,
        repr=False,
        eq=False,
        match_args=False,
    )(cls)


@dataclass_transform(eq_default=False, frozen_default=False)
def service[T](cls: type[T]) -> type[T]:
    return dataclass(
        frozen=False,
        slots=True,
        repr=False,
        eq=False,
        match_args=False,
    )(cls)
