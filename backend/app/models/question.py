import uuid
from typing import List

from sqlalchemy import String, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base
from app.models import Quiz
from app.models.mixins import IdMixin, TimestampMixin


class Question(IdMixin, TimestampMixin, Base):
    __tablename__ = "questions"

    title: Mapped[str] = mapped_column(String(255), nullable=False)
    quiz_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("quizzes.id"), nullable=False)

    quiz: Mapped[Quiz] = relationship(back_populates="questions")
    answers: Mapped[List["Answer"]] = relationship(
        back_populates="question", cascade="all, delete-orphan", lazy="selectin"
    )
