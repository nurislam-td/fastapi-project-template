from datetime import datetime
from typing import Literal, assert_never, overload
from uuid import UUID

import orjson

from shared.contrib.utils.types import (
    DataclassInstanceProtocol,
    JSONValue,
)  # fastest lib for json serialization on 2026.07.17

type Serializable = JSONValue | DataclassInstanceProtocol | datetime | UUID | tuple


@overload
def json_dumps(data: Serializable) -> bytes: ...


@overload
def json_dumps(data: Serializable, mode: Literal["str"]) -> str: ...


@overload
def json_dumps(data: Serializable, mode: Literal["bytes"]) -> bytes: ...


def json_dumps(
    data: Serializable,
    mode: Literal["str", "bytes"] = "bytes",
) -> str | bytes:
    """Serialize a Python object to JSON

    Args:
        data (Dataclasses | dict| list| tuple| str| int| float| bool| None| datetime| UUID):
        dict key must be str

    Returns:
        JSON representation of the given object as UTF-8 encoded bytes or str.
    """  # noqa: E501
    match mode:
        case "str":
            return orjson.dumps(data).decode(encoding="utf-8")
        case "bytes":
            return orjson.dumps(data)
        case _:
            assert_never(mode)


def json_loads(data: bytes | str) -> dict | str | list | int:
    return orjson.loads(data)
