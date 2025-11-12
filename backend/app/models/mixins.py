import uuid

from sqlalchemy import DateTime, func, UUID, String
from sqlalchemy.orm import Mapped, mapped_column, declared_attr


class TimestampMixin:
    @declared_attr
    def created_at(cls) -> Mapped[DateTime]:
        return mapped_column(DateTime, default=func.now())

    @declared_attr
    def updated_at(cls) -> Mapped[DateTime]:
        return mapped_column(DateTime, default=func.now(), onupdate=func.now())


class IdMixin:
    id: Mapped[uuid.UUID] = mapped_column(UUID, primary_key=True, default=uuid.uuid4)


class Auth0IdMixin:
    auth0_id: Mapped[str] = mapped_column(String(255), unique=True)
