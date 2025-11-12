import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.db.repository.base import BaseRepository
from app.models.company import Company
from app.utils.enums import CompanyStatus


class CompanyRepository(BaseRepository[Company]):
    def __init__(self, session: AsyncSession):
        super().__init__(session=session, model=Company)

    async def get_company(self, company_uuid: uuid.UUID):
        stmt = (
            select(self.model)
            .where(self.model.id == company_uuid)
            .options(selectinload(self.model.memberships))
            .options(selectinload(self.model.owner))
            .options(selectinload(self.model.quizzes))
        )
        result = await self.session.execute(stmt)
        return result.scalars().first()

    async def get_companies(self, page_number: int = 1, page_size: int = 10):
        offset = (page_number - 1) * page_size
        stmt = (
            select(self.model)
            .where(self.model.status == CompanyStatus.VISIBLE)
            .options(selectinload(self.model.owner))
            .options(selectinload(self.model.memberships))
            .options(selectinload(self.model.quizzes))
            .offset(offset)
            .limit(page_size)
        )
        result = await self.session.execute(stmt)
        return result.scalars().all()
