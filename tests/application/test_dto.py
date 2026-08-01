# ruff: noqa: PT009, PT027

import unittest
from dataclasses import FrozenInstanceError, fields
from typing import assert_type

from shared.contrib.application.dto import DTO, dto


@dto
class ExampleDTO(DTO):
    value: int


class DTOTestCase(unittest.TestCase):
    def test_decorator_preserves_dataclass_behavior_and_typing(self) -> None:
        instance = ExampleDTO(value=42)

        assert_type(instance, ExampleDTO)
        assert_type(instance.value, int)
        self.assertEqual(instance.as_dict(), {"value": 42})
        self.assertEqual([field.name for field in fields(instance)], ["value"])
        self.assertFalse(hasattr(instance, "__dict__"))

        with self.assertRaises(FrozenInstanceError):
            instance.value = 7  # pyright: ignore[reportAttributeAccessIssue]
