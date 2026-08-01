# ruff: noqa: PT009, PT027

import unittest
from dataclasses import FrozenInstanceError
from typing import assert_type

from shared.contrib.infrastructure.service import frozen_service, service


@frozen_service
class ExampleFrozenService:
    value: int


@service
class ExampleService:
    value: int


class ServiceTestCase(unittest.TestCase):
    def test_frozen_service_applies_immutable_service_contract(self) -> None:
        instance = ExampleFrozenService(value=1)

        assert_type(instance, ExampleFrozenService)
        assert_type(instance.value, int)
        self.assert_service_dataclass_contract(instance, ExampleFrozenService(1))

        with self.assertRaises(FrozenInstanceError):
            instance.value = 2  # pyright: ignore[reportAttributeAccessIssue]

    def test_service_applies_mutable_service_contract(self) -> None:
        instance = ExampleService(value=1)

        assert_type(instance, ExampleService)
        assert_type(instance.value, int)
        self.assert_service_dataclass_contract(instance, ExampleService(1))

        instance.value = 2

        self.assertEqual(instance.value, 2)

    def assert_service_dataclass_contract(
        self,
        instance: ExampleFrozenService | ExampleService,
        other: ExampleFrozenService | ExampleService,
    ) -> None:
        self.assertFalse(hasattr(instance, "__dict__"))
        self.assertFalse(hasattr(type(instance), "__match_args__"))
        self.assertNotEqual(instance, other)
        self.assertNotEqual(repr(instance), f"{type(instance).__name__}(value=1)")
