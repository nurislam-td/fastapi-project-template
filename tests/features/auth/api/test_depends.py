# ruff: noqa: PT009

import unittest
from inspect import unwrap
from uuid import uuid4

import pytest
from fastapi.security import HTTPAuthorizationCredentials

from shared.features.auth.api.depends import get_current_token, validate_token
from shared.features.auth.application.exceptions import UserNotAuthenticatedError
from shared.features.user.application.dto.user import Gender, UserDTO


class StubAuthenticateUserHandler:
    def __init__(self, user: UserDTO) -> None:
        self.user = user

    async def call(self, access_token: str) -> UserDTO:
        self.access_token = access_token
        return self.user


class AuthDependsTestCase(unittest.IsolatedAsyncioTestCase):
    async def test_extracts_bearer_token(self) -> None:
        credentials = HTTPAuthorizationCredentials(
            scheme="Bearer",
            credentials="access-token",
        )

        token = await get_current_token(credentials)

        self.assertEqual(token, "access-token")

    async def test_rejects_request_without_bearer_token(self) -> None:
        with pytest.raises(UserNotAuthenticatedError):
            await get_current_token(None)

    async def test_returns_authenticated_user(self) -> None:
        user_id = uuid4()
        user = UserDTO(
            id=user_id,
            email="user@example.com",
            password=b"password-hash",
            first_name="Ada",
            last_name="Lovelace",
            gender=Gender.FEMALE,
        )
        handler = StubAuthenticateUserHandler(user)

        authenticated_user = await unwrap(validate_token)(
            "access-token",
            handler,
        )

        self.assertEqual(authenticated_user, user)
        self.assertEqual(handler.access_token, "access-token")
