import uuid
from typing import Generic, Type, TypeVar

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

T = TypeVar("T")


class BaseRepository(Generic[T]):
    def __init__(self, session: AsyncSession, model: Type[T]):
        self.session = session
        self.model = model

    async def get_list(self, page_number: int = 1, page_size: int = 10):
        offset = (page_number - 1) * page_size
        stmt = select(self.model).offset(offset).limit(page_size)
        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def get_by_id(self, obj_uuid: uuid.UUID):
        instance = await self.session.get(self.model, obj_uuid)
        return instance

    async def get_by_ids(self, ids: list[uuid.UUID]):
        stmt = select(self.model).where(self.model.id.in_(ids))
        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def get_by_field(self, field_name: str, value):
        stmt = select(self.model).where(getattr(self.model, field_name) == value)
        result = await self.session.execute(stmt)
        return result.scalars().first()

    async def create(self, obj: T):
        self.session.add(obj)
        await self.session.flush()
        return obj

    async def create_many(self, objs: list[T]):
        self.session.add_all(objs)
        await self.session.flush()
        return objs

    async def update(self, obj_id: uuid.UUID, data: dict):
        instance = await self.get_by_id(obj_id)
        for field, value in data.items():
            setattr(instance, field, value)
        await self.session.flush()
        return instance

    async def delete(self, obj_id: uuid.UUID):
        instance = await self.get_by_id(obj_id)
        await self.session.delete(instance)
        await self.session.flush()
