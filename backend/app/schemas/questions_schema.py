import uuid
from typing import Optional, List

from pydantic import BaseModel, Field, ConfigDict

from app.schemas.answer_schema import AnswerCreate, AnswerResponse


class QuestionCreate(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    title: str = Field(..., min_length=3, max_length=50)
    answers: List[AnswerCreate] = Field(..., min_length=2, max_length=4)


class QuestionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID = Field(None)
    title: str = Field(..., min_length=3, max_length=50)
    answers: List[AnswerResponse] = Field(None)


class QuestionUpdate(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    title: Optional[str] = Field(None)
