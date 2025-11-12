import uuid
from typing import Optional, List

from pydantic import BaseModel, Field, ConfigDict

from app.schemas import QuestionCreate, QuestionResponse


class QuizCreate(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    title: str = Field(..., min_length=3, max_length=50)
    description: str = Field(None, max_length=255)
    frequency: int = Field(0)
    questions: List[QuestionCreate] = Field([])
    company_id: uuid.UUID = Field(None)


class QuizResponse(QuizCreate):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID = Field(...)
    questions: List[QuestionResponse] = Field([])


class QuizUpdate(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: Optional[uuid.UUID] = Field(None)
    title: Optional[str] = Field(None)
    description: Optional[str] = Field(None, max_length=255)
    frequency: Optional[int] = Field(None)


class QuizPaginatedResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    items: List[QuizResponse] = Field(...)
