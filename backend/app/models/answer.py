import uuid

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base
from app.models.mixins import IdMixin, TimestampMixin


class Answer(Base, IdMixin, TimestampMixin):
    __tablename__ = "answers"

    title: Mapped[str] = mapped_column(String(255), nullable=False)
    is_correct: Mapped[bool] = mapped_column(nullable=False)
    question_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("questions.id"))

    question: Mapped["Question"] = relationship(back_populates="answers")
