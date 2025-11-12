import uuid

from sqlalchemy import ForeignKey, Integer, JSON
from sqlalchemy.ext.mutable import MutableList
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base
from app.models.mixins import IdMixin, TimestampMixin


class QuizResult(Base, IdMixin, TimestampMixin):
    __tablename__ = "quiz_results"

    user_answers: Mapped[list] = mapped_column(MutableList.as_mutable(JSON))
    score: Mapped[int] = mapped_column(Integer, default=0)

    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"))
    quiz_attempt_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("quiz_attempts.id"))

    user: Mapped["User"] = relationship("User", back_populates="quiz_results")
    quiz_attempt: Mapped["QuizAttempt"] = relationship(
        "QuizAttempt", back_populates="quiz_results"
    )
