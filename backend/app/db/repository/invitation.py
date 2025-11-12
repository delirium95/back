import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.repository.base import BaseRepository
from app.models import Invitation
from app.utils.enums.enums import MembershipRequest, MembershipStatus


class InvitationRepository(BaseRepository[Invitation]):
    def __init__(self, session: AsyncSession):
        super().__init__(session=session, model=Invitation)

    async def get_user_invitations(self, user_uuid: uuid.UUID):
        stmt = select(self.model).where(
            (self.model.type == MembershipRequest.INVITE.value)
            & (self.model.receiver_id == user_uuid)
        )
        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def get_user_requests(self, user_uuid: uuid.UUID):
        stmt = select(self.model).where(
            (self.model.type == MembershipRequest.REQUEST.value)
            & (self.model.sender_id == user_uuid)
        )
        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def get_pending_requests(self, user_uuid: uuid.UUID):
        stmt = select(self.model).where(
            (self.model.type == MembershipRequest.REQUEST.value)
            & (self.model.receiver_id == user_uuid)
            & (self.model.status == MembershipStatus.PENDING.value)
        )
        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def get_sent_invitations(self, user_uuid: uuid.UUID):
        stmt = select(self.model).where(
            (self.model.type == MembershipRequest.INVITE.value)
            & (self.model.sender_id == user_uuid)
        )
        result = await self.session.execute(stmt)
        return result.scalars().all()
