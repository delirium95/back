import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.repository import BaseRepository
from app.models.notifications import Notification


class NotificationsRepository(BaseRepository[Notification]):
    def __init__(self, session: AsyncSession):
        super().__init__(session=session, model=Notification)

    async def get_notifications(self, user_id: uuid.UUID):
        stmt = select(self.model).where(self.model.user_id == user_id)
        result = await self.session.execute(stmt)
        return result.scalars().all()
