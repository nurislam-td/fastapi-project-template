from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from shared.contrib.infrastructure.service import frozen_service
from shared.features.user.infrastructure.models import User


@frozen_service
class UserDAO:
    session: AsyncSession

    async def get_by_email(self, email: str) -> User | None:
        query = select(User).where(User.email == email)
        return (await self.session.execute(query)).scalar_one_or_none()

    async def get_by_id(self, user_id: UUID) -> User | None:
        query = select(User).where(User.id == user_id)
        return (await self.session.execute(query)).scalar_one_or_none()

    async def check_email_exists(self, email: str) -> bool:
        query = select(User.id).where(User.email == email)
        return await self.session.scalar(query) is not None

    async def create(self, user: User) -> UUID:
        self.session.add(user)
        await self.session.flush()
        return user.id
