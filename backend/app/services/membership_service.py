import logging
import uuid

from app.db import UnitOfWork
from app.models.membership import Membership
from app.schemas.membership_schema import MembershipList, MembershipDetail
from app.utils.enums.enums import UserRole
from app.utils.exceptions import (
    InvalidIdException,
    CompanyNotExistException,
    WrongOwnerException,
)


class MembershipService:
    def __init__(self, uow: UnitOfWork):
        self.uow = uow

    async def get_memberships(
        self,
        company_id,
        user_id,
        company_service,
        page_number: int = 1,
        page_size: int = 10,
    ):
        company = await company_service.get_company(company_id, user_id)
        async with self.uow as uow:
            orm_memberships = await uow.memberships.get_paginated_memberships(
                company.id, page_number, page_size
            )
            return MembershipList(memberships=orm_memberships)

    async def get_admins(self, user_uuid: uuid.UUID, company_id: str):
        try:
            company_uuid = uuid.UUID(company_id)
        except ValueError:
            logging.error(f"Invalid id: {company_id}")
            raise InvalidIdException
        async with self.uow as uow:
            company = await uow.companies.get_company(company_uuid)
            if not company:
                raise CompanyNotExistException
            if company.owner_id != user_uuid:
                raise WrongOwnerException
            memberships = await uow.memberships.get_paginated_memberships(company_uuid)
            admin_list: list[MembershipDetail] = []
            for membership in memberships:
                if membership.role == UserRole.ADMIN.value:
                    admin_list.append(MembershipDetail.model_validate(membership))
            return MembershipList(memberships=admin_list)

    async def remove_user_from_company(self, company_id: str, user_id: str, owner_id):
        try:
            company_uuid = uuid.UUID(company_id)
            user_uuid = uuid.UUID(user_id)
        except ValueError:
            logging.error(f"Invalid id: {company_id} or {user_id}")
            raise InvalidIdException
        async with self.uow as uow:
            company = await uow.companies.get_company(company_uuid)
            if not company:
                raise CompanyNotExistException
            if company.owner_id != owner_id:
                raise WrongOwnerException
            memberships = await uow.memberships.get_paginated_memberships(company_uuid)
            for membership in memberships:
                if membership.user_id == user_uuid:
                    await uow.memberships.delete(membership.id)

    async def leave_company(self, company_id: str, user_id: uuid.UUID):
        try:
            company_uuid = uuid.UUID(company_id)
        except ValueError:
            logging.error(f"Invalid id: {company_id} or {user_id}")
            raise InvalidIdException
        async with self.uow as uow:
            company = await uow.companies.get_company(company_uuid)
            if not company:
                raise CompanyNotExistException
            memberships = await uow.memberships.get_paginated_memberships(company_uuid)
            for membership in memberships:
                if membership.user_id == user_id:
                    await uow.memberships.delete(membership.id)
            return await uow.memberships.get_by_field("user_id", user_id)

    async def appoint_admin(
        self, user_uuid: str, company_uuid: str, owner_id: uuid.UUID
    ):
        try:
            company_uuid = uuid.UUID(company_uuid)
            user_uuid = uuid.UUID(user_uuid)
        except ValueError:
            logging.error(f"Invalid id: {company_uuid} or {user_uuid}")
            raise InvalidIdException
        async with self.uow as uow:
            user = await uow.users.get_by_id(user_uuid)
            if not user:
                raise InvalidIdException
            company = await uow.companies.get_company(company_uuid)
            if not company:
                raise CompanyNotExistException
            if company.owner_id != owner_id:
                raise WrongOwnerException
            memberships = await uow.memberships.get_paginated_memberships(company_uuid)
            for membership in memberships:
                if membership.user_id == user_uuid:
                    return await uow.memberships.update(
                        membership.id, data={"role": UserRole.ADMIN.value}
                    )
            return await uow.memberships.create(
                Membership(
                    company_id=company.id,
                    user_id=user.id,
                    role=UserRole.ADMIN.value,
                )
            )
