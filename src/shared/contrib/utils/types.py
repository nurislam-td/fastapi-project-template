from dataclasses import Field
from typing import Any, ClassVar, Protocol

type JSONScalar = str | int | float | bool | None

type JSONValue = JSONScalar | list[JSONValue] | dict[str, JSONValue]
type JSONObject = dict[str, JSONValue]


class DataclassInstanceProtocol(Protocol):
    __dataclass_fields__: ClassVar[dict[str, Field[Any]]]
