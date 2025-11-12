import uuid

from sqlalchemy import String, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base
from app.models.mixins import TimestampMixin, IdMixin
from app.utils.enums.enums import MembershipStatus


class Invitation(Base, TimestampMixin, IdMixin):
    __tablename__ = "invitations"

    company_id: Mapped[uuid.UUID] = mapped_column(UUID, nullable=False, index=True)
    receiver_id: Mapped[str] = mapped_column(UUID, nullable=False)
    sender_id: Mapped[str] = mapped_column(UUID, nullable=False, index=True)
    status: Mapped[str] = mapped_column(
        String(255), default=MembershipStatus.PENDING.value, nullable=False
    )
    type: Mapped[str] = mapped_column(String(255), nullable=False)
