import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.repository.base import BaseRepository
from app.models.membership import Membership


class MembershipRepository(BaseRepository[Membership]):
    def __init__(self, session: AsyncSession):
        super().__init__(session=session, model=Membership)

    async def get_paginated_memberships(
        self, company_id: uuid.UUID, page_number: int = 1, page_size: int = 10
    ):
        offset = (page_number - 1) * page_size
        stmt = (
            select(self.model)
            .where(self.model.company_id == company_id)
            .offset(offset)
            .limit(page_size)
        )
        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def get_memberships_ids(self, company_id: uuid.UUID):
        stmt = select(self.model.user_id).where(self.model.company_id == company_id)
        result = await self.session.execute(stmt)
        return [row[0] for row in result.all()]

    async def get_membership(self, user_uuid: uuid.UUID, company_uuid: uuid.UUID):
        stmt = select(self.model).where(
            (self.model.user_id == user_uuid) & (self.model.company_id == company_uuid)
        )
        result = await self.session.execute(stmt)
        return result.scalars().first()

    async def get_membership_by_user_id(self, user_id: uuid.UUID):
        stmt = (
            select(self.model.company_id)
            .where(self.model.user_id == user_id)
            .group_by(self.model.company_id)
        )
        result = await self.session.execute(stmt)
        return result.all()
