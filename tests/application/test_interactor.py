# ruff: noqa: PT009, PT027

import unittest
from dataclasses import FrozenInstanceError
from typing import assert_type

from shared.contrib.application.use_case import interactor


@interactor
class ExampleInteractor:
    dependency: object


class InteractorTestCase(unittest.TestCase):
    def test_decorator_applies_interactor_dataclass_contract(self) -> None:
        dependency = object()
        instance = ExampleInteractor(dependency=dependency)

        assert_type(instance, ExampleInteractor)
        assert_type(instance.dependency, object)
        self.assertIs(instance.dependency, dependency)
        self.assertFalse(hasattr(instance, "__dict__"))
        self.assertFalse(hasattr(ExampleInteractor, "__match_args__"))
        self.assertNotEqual(instance, ExampleInteractor(dependency=dependency))
        self.assertNotEqual(
            repr(instance),
            f"ExampleInteractor(dependency={dependency!r})",
        )

        with self.assertRaises(FrozenInstanceError):
            instance.dependency = object()  # pyright: ignore[reportAttributeAccessIssue]
