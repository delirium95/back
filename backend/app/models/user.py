from typing import List, Optional

from pydantic import EmailStr
from sqlalchemy import String, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base
from app.models.mixins import TimestampMixin, IdMixin


class User(TimestampMixin, IdMixin, Base):
    __tablename__ = "users"

    first_name: Mapped[str] = mapped_column(String(50), nullable=False)
    last_name: Mapped[str] = mapped_column(String(50), nullable=False)
    email: Mapped[EmailStr] = mapped_column(
        String(255), unique=True, nullable=False, index=True
    )
    password: Mapped[Optional[str]] = mapped_column(String(255))
    auth0id: Mapped[Optional[str]] = mapped_column(String(255), unique=True, index=True)
    total_score: Mapped[int] = mapped_column(Integer, default=0, nullable=True)

    companies: Mapped[List["Company"]] = relationship(
        "Company",
        back_populates="owner",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    memberships: Mapped[List["Membership"]] = relationship(
        "Membership",
        back_populates="user",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
    quiz_attempts: Mapped[List["QuizAttempt"]] = relationship(
        "QuizAttempt", back_populates="user"
    )
    quiz_results: Mapped[List["QuizResult"]] = relationship(
        "QuizResult", back_populates="user"
    )
    notifications: Mapped[List["Notification"]] = relationship(
        "Notification", back_populates="user"
    )

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"
