# ruff: noqa: PT009

import unittest
from uuid import UUID, uuid4

import pytest

from shared.features.user.application.dto.user import CreateUserDTO, Gender, UserDTO
from shared.features.user.application.exceptions import UserNotExistsError
from shared.features.user.infrastructure.adapters.repo import UserRepo
from shared.features.user.infrastructure.models import User


class StubUserDAO:
    def __init__(self, user: User | None = None) -> None:
        self.user = user

    async def get_by_email(self, email: str) -> User | None:
        self.requested_email = email
        return self.user

    async def get_by_id(self, user_id: UUID) -> User | None:
        self.requested_user_id = user_id
        return self.user

    async def check_email_exists(self, email: str) -> bool:
        self.requested_email = email
        return self.user is not None

    async def create(self, user: User) -> UUID:
        self.created_user = user
        user.id = uuid4()
        return user.id


def make_user() -> User:
    return User(
        id=uuid4(),
        email="user@example.com",
        password=b"password-hash",
        first_name="Ada",
        last_name="Lovelace",
        gender=Gender.FEMALE,
        age=36,
    )


class UserRepoTestCase(unittest.IsolatedAsyncioTestCase):
    async def test_converts_user_model_to_dto(self) -> None:
        user = make_user()
        dao = StubUserDAO(user)
        repo = UserRepo(dao)  # type: ignore[arg-type]

        result = await repo.get_user_by_id(user.id)

        self.assertEqual(
            result,
            UserDTO(
                id=user.id,
                email=user.email,
                password=user.password,
                first_name=user.first_name,
                last_name=user.last_name,
                gender=Gender.FEMALE,
                age=user.age,
            ),
        )

    async def test_required_lookup_raises_application_error(self) -> None:
        user_id = uuid4()
        repo = UserRepo(StubUserDAO())  # type: ignore[arg-type]

        with pytest.raises(UserNotExistsError) as raised:
            await repo.get_user_by_id(user_id)

        self.assertEqual(raised.value.id, user_id)

    async def test_optional_lookup_returns_none(self) -> None:
        repo = UserRepo(StubUserDAO())  # type: ignore[arg-type]

        result = await repo.get_maybe_user_by_id(uuid4())

        self.assertIsNone(result)

    async def test_converts_create_dto_before_persisting(self) -> None:
        dao = StubUserDAO()
        repo = UserRepo(dao)  # type: ignore[arg-type]
        create_user = CreateUserDTO(
            email="user@example.com",
            password=b"password-hash",
            first_name="Ada",
            last_name="Lovelace",
            gender=Gender.FEMALE,
            age=36,
        )

        user_id = await repo.create_user(create_user)

        self.assertEqual(user_id, dao.created_user.id)
        self.assertEqual(dao.created_user.email, create_user.email)
        self.assertEqual(dao.created_user.password, create_user.password)
        self.assertEqual(dao.created_user.gender, create_user.gender)
