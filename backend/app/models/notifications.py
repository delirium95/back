import uuid

from sqlalchemy import String, ForeignKey
from sqlalchemy.orm import mapped_column, Mapped, relationship

from app.db import Base
from app.models.mixins import TimestampMixin, IdMixin
from app.utils.enums import NotificationStatus


class Notification(IdMixin, TimestampMixin, Base):
    __tablename__ = "notifications"

    status: Mapped[str] = mapped_column(
        String(255), default=NotificationStatus.UNREAD.value, nullable=True
    )
    message: Mapped[str] = mapped_column(String(255), nullable=True)
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"))

    user: Mapped["User"] = relationship("User", back_populates="notifications")
