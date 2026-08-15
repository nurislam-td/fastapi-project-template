from dataclasses import dataclass
from typing import ClassVar, dataclass_transform


@dataclass_transform(eq_default=False, frozen_default=True)
def exception[T](cls: type[T]) -> type[T]:
    return dataclass(
        frozen=True,
        slots=True,
        repr=False,
        eq=False,
        match_args=False,
    )(cls)


@exception
class AppError(Exception):
    reason_code: ClassVar[str] = "UNKNOWN_REASON"  # code name for error

    @property
    def message(self) -> str:  # field for presentation
        return "AppError"
