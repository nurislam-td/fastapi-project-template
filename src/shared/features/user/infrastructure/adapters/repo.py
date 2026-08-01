from uuid import UUID

from shared.contrib.infrastructure.service import frozen_service
from shared.features.user.application.dto.user import CreateUserDTO, UserDTO
from shared.features.user.application.exceptions import UserNotExistsError
from shared.features.user.application.ports.repo import IUserRepo
from shared.features.user.infrastructure.converters.dto_to_model import (
    create_user_converter,
)
from shared.features.user.infrastructure.converters.model_to_dto.user import (
    user_converter,
)
from shared.features.user.infrastructure.dao import UserDAO


@frozen_service
class UserRepo(IUserRepo):
    dao: UserDAO

    async def get_user_by_email(self, email: str) -> UserDTO:
        user = await self.dao.get_by_email(email)
        if user is None:
            raise UserNotExistsError(email=email)
        return user_converter(user)

    async def get_user_by_id(self, user_id: UUID) -> UserDTO:
        user = await self.dao.get_by_id(user_id)
        if user is None:
            raise UserNotExistsError(id=user_id)
        return user_converter(user)

    async def get_maybe_user_by_id(self, user_id: UUID) -> UserDTO | None:
        user = await self.dao.get_by_id(user_id)
        return user_converter(user) if user else None

    async def check_user_email_exists(self, email: str) -> bool:
        return await self.dao.check_email_exists(email)

    async def create_user(self, user: CreateUserDTO) -> UUID:
        return await self.dao.create(create_user_converter(user))
