# ruff: noqa: PT009

import unittest
from secrets import token_urlsafe

from shared.features.auth.api.v1.converters import signup_converter
from shared.features.auth.api.v1.schemas import SignUpSchema
from shared.features.auth.application.dto.user import Gender, SignUpDTO


class SignUpConverterTestCase(unittest.TestCase):
    def test_returns_application_dto(self) -> None:
        password = token_urlsafe()
        schema = SignUpSchema(
            email="user@example.com",
            password=password,
            first_name="Ada",
            last_name="Lovelace",
            gender=Gender.FEMALE,
            age=36,
        )

        self.assertEqual(
            signup_converter(schema),
            SignUpDTO(
                email="user@example.com",
                password=password,
                first_name="Ada",
                last_name="Lovelace",
                gender=Gender.FEMALE,
                age=36,
            ),
        )
