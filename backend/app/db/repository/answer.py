from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.repository.base import BaseRepository
from app.models.answer import Answer
from app.models.question import Question
from app.schemas import AnswerCreate


class AnswerRepository(BaseRepository[Answer]):
    def __init__(self, session: AsyncSession):
        super().__init__(session=session, model=Answer)

    async def add_answer(self, question: Question, data: AnswerCreate):
        answer = Answer(**data.model_dump())
        if len(question.answers) < 4:
            question.answers.append(answer)
        else:
            raise HTTPException(
                status_code=400, detail="Question can only have up to 4 answers."
            )
        await self.session.flush()
        return answer
