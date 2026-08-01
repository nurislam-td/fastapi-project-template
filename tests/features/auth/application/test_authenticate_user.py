# ruff: noqa: PT009

import unittest
from uuid import UUID, uuid4

import pytest

from shared.features.auth.application.dto.jwt import UserPayload
from shared.features.auth.application.dto.user import AuthenticatedUserDTO, Gender
from shared.features.auth.application.exceptions import UserNotAuthenticatedError
from shared.features.auth.application.ports.jwt import InvalidTokenError
from shared.features.auth.application.use_cases.authenticate_user import (
    AuthenticateUserHandler,
)
from shared.features.user.application.dto.user import Gender as UserGender
from shared.features.user.application.dto.user import UserDTO


class StubJwtDecoder:
    def __init__(
        self,
        payload: UserPayload | None = None,
        error: Exception | None = None,
    ) -> None:
        self.payload = payload
        self.error = error

    def decode_access(self, access_token: str) -> UserPayload:
        self.access_token = access_token
        if self.error is not None:
            raise self.error
        if self.payload is None:
            msg = "StubJwtDecoder requires a payload or an error"
            raise RuntimeError(msg)
        return self.payload


class StubUserRepo:
    def __init__(self, user: UserDTO | None) -> None:
        self.user = user

    async def get_maybe_user_by_id(self, user_id: UUID) -> UserDTO | None:
        self.requested_user_id = user_id
        return self.user


class AuthenticateUserHandlerTestCase(unittest.IsolatedAsyncioTestCase):
    async def test_returns_existing_user(self) -> None:
        user_id = uuid4()
        user = UserDTO(
            id=user_id,
            email="user@example.com",
            password=b"password-hash",
            first_name="Ada",
            last_name="Lovelace",
            gender=UserGender.FEMALE,
        )
        decoder = StubJwtDecoder(UserPayload(user_id=user_id))
        user_repo = StubUserRepo(user)
        handler = AuthenticateUserHandler(decoder, user_repo)  # type: ignore[arg-type]

        authenticated_user = await handler.call("access-token")

        self.assertEqual(
            authenticated_user,
            AuthenticatedUserDTO(
                id=user_id,
                email="user@example.com",
                first_name="Ada",
                last_name="Lovelace",
                gender=Gender.FEMALE,
            ),
        )
        self.assertFalse(hasattr(authenticated_user, "password"))
        self.assertEqual(decoder.access_token, "access-token")
        self.assertEqual(user_repo.requested_user_id, user_id)

    async def test_rejects_invalid_token(self) -> None:
        decoder = StubJwtDecoder(error=InvalidTokenError())
        handler = AuthenticateUserHandler(  # type: ignore[arg-type]
            decoder,
            StubUserRepo(None),
        )

        with pytest.raises(UserNotAuthenticatedError):
            await handler.call("invalid-token")

    async def test_rejects_unknown_user(self) -> None:
        decoder = StubJwtDecoder(UserPayload(user_id=uuid4()))
        handler = AuthenticateUserHandler(  # type: ignore[arg-type]
            decoder,
            StubUserRepo(None),
        )

        with pytest.raises(UserNotAuthenticatedError):
            await handler.call("access-token")

    async def test_does_not_mask_repository_error(self) -> None:
        class FailingUserRepo:
            async def get_maybe_user_by_id(self, user_id: UUID) -> UserDTO | None:
                self.requested_user_id = user_id
                raise ConnectionError

        decoder = StubJwtDecoder(UserPayload(user_id=uuid4()))
        handler = AuthenticateUserHandler(  # type: ignore[arg-type]
            decoder,
            FailingUserRepo(),
        )

        with pytest.raises(ConnectionError):
            await handler.call("access-token")
