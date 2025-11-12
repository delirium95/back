import uuid
from typing import List

from sqlalchemy import String, Enum, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base
from app.models.mixins import IdMixin, TimestampMixin
from app.utils.enums import CompanyStatus


class Company(IdMixin, TimestampMixin, Base):
    __tablename__ = "companies"

    name: Mapped[str] = mapped_column(
        String(255), unique=True, nullable=False, index=True
    )
    description: Mapped[str] = mapped_column(String(255), nullable=True)
    status: Mapped[CompanyStatus] = mapped_column(
        Enum(CompanyStatus, name="company_status"),
        nullable=False,
        default=CompanyStatus.VISIBLE,
    )
    owner_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id"), nullable=False, index=True
    )

    memberships: Mapped[List["Membership"]] = relationship(
        "Membership", back_populates="company", cascade="all, delete-orphan"
    )
    quizzes: Mapped[List["Quiz"]] = relationship("Quiz", back_populates="company")
    owner: Mapped["User"] = relationship("User", back_populates="companies")
