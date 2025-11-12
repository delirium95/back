import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.db.repository.base import BaseRepository
from app.models import Quiz
from app.models.answer import Answer
from app.models.question import Question
from app.schemas import QuestionCreate


class QuestionRepository(BaseRepository[Question]):
    def __init__(self, session: AsyncSession):
        super().__init__(session=session, model=Question)

    async def get_question(self, question_id):
        stmt = (
            select(self.model)
            .where(self.model.id == question_id)
            .options(selectinload(self.model.answers))
        )
        result = await self.session.execute(stmt)
        return result.scalars().first()

    async def get_by_ids(self, ids: list[uuid.UUID]):
        stmt = (
            select(self.model)
            .where(Question.id.in_(ids))
            .options(selectinload(Question.answers))
        )
        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def add_question(self, quiz: Quiz, data: QuestionCreate):
        question = Question(**data.model_dump(exclude={"answers"}))
        self.session.add(question)
        await self.session.flush()
        answers = [
            Answer(**answer.model_dump(), question=question) for answer in data.answers
        ]
        self.session.add_all(answers)
        await self.session.flush()
        question.answers = answers
        question.quiz_id = quiz.id
        quiz.questions.append(question)
        await self.session.flush()
        return quiz
