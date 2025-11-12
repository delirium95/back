import uuid

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base
from app.models.mixins import IdMixin, TimestampMixin
from app.utils.enums.enums import UserRole


class Membership(Base, IdMixin, TimestampMixin):
    __tablename__ = "memberships"

    role: Mapped[str] = mapped_column(
        String(255), default=UserRole.USER.value, nullable=True
    )
    company_id: Mapped[str] = mapped_column(
        ForeignKey("companies.id"), nullable=False, index=True
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id"), nullable=False, index=True
    )

    user = relationship("User", back_populates="memberships")
    company = relationship("Company", back_populates="memberships")
