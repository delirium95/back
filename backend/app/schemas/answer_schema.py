from typing import Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class AnswerCreate(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    title: str = Field(...)
    is_correct: bool = Field(...)


class AnswerResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID = Field(...)
    title: str = Field(...)
    is_correct: bool = Field(...)


class AnswerUpdate(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: Optional[UUID] = Field(None)
    title: Optional[str] = Field(None)
    is_correct: Optional[bool] = Field(None)
    question_id: Optional[UUID] = Field(None)
