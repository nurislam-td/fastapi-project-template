from dataclasses import asdict, dataclass
from typing import Any, dataclass_transform


@dataclass_transform(frozen_default=True)
def dto[T](cls: type[T]) -> type[T]:
    return dataclass(slots=True, frozen=True)(cls)


@dto
class DTO:
    def as_dict(self) -> dict[str, Any]:
        return asdict(self)
