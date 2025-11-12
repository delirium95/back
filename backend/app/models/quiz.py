from typing import List
from uuid import UUID

from sqlalchemy import String, Integer, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base
from app.models.mixins import IdMixin, TimestampMixin


class Quiz(IdMixin, TimestampMixin, Base):
    __tablename__ = "quizzes"

    title: Mapped[str] = mapped_column(String(50), nullable=False)
    description: Mapped[str] = mapped_column(String(255), nullable=False)
    frequency: Mapped[int] = mapped_column(Integer, default=0)
    company_id: Mapped[UUID] = mapped_column(ForeignKey("companies.id"))

    questions: Mapped[List["Question"]] = relationship(
        back_populates="quiz", cascade="all, delete-orphan"
    )
    company: Mapped["Company"] = relationship("Company", back_populates="quizzes")
    quiz_attempts: Mapped[List["QuizAttempt"]] = relationship(
        "QuizAttempt", back_populates="quiz"
    )
