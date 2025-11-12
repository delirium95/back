import uuid

from sqlalchemy import ForeignKey, Integer, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column, relationship, declared_attr

from app.db import Base
from app.models.mixins import IdMixin


class QuizAttempt(Base, IdMixin):
    __tablename__ = "quiz_attempts"

    score: Mapped[int] = mapped_column(Integer, default=0)
    is_completed: Mapped[bool] = mapped_column(default=False)
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"))
    quiz_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("quizzes.id"))

    @declared_attr
    def attempt_created(cls) -> Mapped[DateTime]:
        return mapped_column(DateTime, default=func.now())

    @declared_attr
    def attempt_continued(cls) -> Mapped[DateTime]:
        return mapped_column(DateTime, default=func.now(), onupdate=func.now())

    @declared_attr
    def attempt_finished(clas) -> Mapped[DateTime]:
        return mapped_column(DateTime, default=None)

    quiz_results: Mapped["QuizResult"] = relationship(
        "QuizResult", back_populates="quiz_attempt"
    )
    user: Mapped["User"] = relationship(back_populates="quiz_attempts")
    quiz: Mapped["Quiz"] = relationship(back_populates="quiz_attempts")
