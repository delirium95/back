from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.repository.base import BaseRepository
from app.models import User
from app.schemas import SignUpRequest


class UserRepository(BaseRepository[User]):
    def __init__(self, session: AsyncSession):
        super().__init__(session=session, model=User)

    async def create_user(self, data: SignUpRequest):
        new_user = User(
            first_name=data.first_name,
            last_name=data.last_name,
            email=data.email,
            password=data.password,
        )
        return await self.create(new_user)

    async def get_users(self):
        stmt = select(self.model)
        result = await self.session.execute(stmt)
        return result.scalars().all()
