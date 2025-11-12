import uuid
from typing import Optional

from pydantic import BaseModel, Field, ConfigDict


class QuizAttemptCreate(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    score: int = Field()
    is_completed: bool = Field()

    quiz_id: uuid.UUID = Field()
    user_id: uuid.UUID = Field()


class QuizAttemptUpdate(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    score: Optional[int] = Field(None)
    is_completed: Optional[bool] = Field(None)

    quiz_id: Optional[uuid.UUID] = Field(None)
    user_id: Optional[uuid.UUID] = Field(None)


class QuizAttemptResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID = Field()
    score: int = Field()
    is_completed: bool = Field()
    quiz_id: uuid.UUID = Field()
    user_id: uuid.UUID = Field()


class UserAttempt(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    question_id: uuid.UUID = Field()
    answer_id: list[uuid.UUID] = Field()


class ReceivedAnswers(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    answers: list[UserAttempt] = Field([])
