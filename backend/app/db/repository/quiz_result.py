import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.db.repository import BaseRepository
from app.models.quiz_results import QuizResult


class QuizResultRepository(BaseRepository[QuizResult]):
    def __init__(self, session: AsyncSession):
        super().__init__(session=session, model=QuizResult)

    async def get_quiz_result(self, quiz_result_uuid: uuid.UUID):
        stmt = (
            select(self.model)
            .where(self.model.id == quiz_result_uuid)
            .options(
                selectinload(self.model.quiz_attempt),
                selectinload(self.model.user),
            )
        )
        result = await self.session.execute(stmt)
        return result.scalars().first()
