import uuid

from pygments.lexers import q
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.db.repository.base import BaseRepository
from app.models import Quiz
from app.models.answer import Answer
from app.models.question import Question
from app.schemas import QuizCreate, QuizUpdate


class QuizRepository(BaseRepository[Quiz]):
    def __init__(self, session: AsyncSession):
        super().__init__(session=session, model=Quiz)

    async def create_quiz(self, data: QuizCreate):
        quiz = await self.create(
            Quiz(
                title=data.title,
                description=data.description,
                company_id=data.company_id,
                questions=[
                    Question(
                        title=q.title,
                        answers=[
                            Answer(title=a.title, is_correct=a.is_correct)
                            for a in q.answers
                        ],
                    )
                    for q in data.questions
                ],
            )
        )
        await self.session.flush()
        return quiz

    async def get_quiz(self, quiz_id: uuid.UUID):
        stmt = (
            select(self.model)
            .where(self.model.id == quiz_id)
            .options(selectinload(self.model.company))
            .options(selectinload(self.model.questions).selectinload(Question.answers))
        )
        result = await self.session.execute(stmt)
        return result.scalars().first()

    async def get_quizzes(
        self, company_id: uuid.UUID, page_number: int = 1, page_size: int = 10
    ):
        offset = (page_number - 1) * page_size
        stmt = (
            select(self.model)
            .where(self.model.company_id == company_id)
            .options(selectinload(self.model.company))
            .options(selectinload(self.model.questions).selectinload(Question.answers))
            .offset(offset)
            .limit(page_size)
        )
        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def get_company_quizzes(self, company_id: uuid.UUID):
        stmt = (
            select(self.model)
            .where(self.model.company_id == company_id)
            .options(selectinload(self.model.company))
            .options(selectinload(self.model.questions).selectinload(Question.answers))
        )
        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def update_quiz(self, quiz: Quiz, data: QuizUpdate):
        quiz_data = data.model_dump(exclude_unset=True)
        if quiz_data:
            await self.update(quiz.id, quiz_data)
        await self.session.flush()
        return quiz
