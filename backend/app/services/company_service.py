import logging
import uuid

from app.db import UnitOfWork
from app.models import Company
from app.models.membership import Membership
from app.schemas.company_schema import CompanyList, CompanyBase, CompanyUpdate
from app.utils.enums import CompanyStatus
from app.utils.exceptions import (
    InvalidIdException,
    CompanyNotExistException,
    DublicateCompanyException,
    WrongOwnerException,
)
from app.utils.exceptions.exceptions import HiddenCompanyException


class CompanyService:
    def __init__(self, uow: UnitOfWork):
        self.uow = uow

    async def get_companies_list(self, page_number: int = 1, page_size: int = 10):
        async with self.uow as uow:
            orm_companies = await uow.companies.get_companies(page_number, page_size)
        companies = CompanyList(companies=orm_companies)
        logging.info(f"Retrieved companies list length:{len(orm_companies)}")
        return companies

    async def get_company(self, company_uuid: str, user_uuid: uuid.UUID):
        try:
            company_uuid = uuid.UUID(company_uuid)
        except ValueError:
            logging.error(f"Invalid id: {company_uuid}")
            raise InvalidIdException
        async with self.uow as uow:
            instance = await uow.companies.get_company(company_uuid)
        if not instance:
            logging.error(f"Company with id {company_uuid} not found")
            raise CompanyNotExistException
        if instance.owner_id != user_uuid:
            raise WrongOwnerException
        if instance.status == CompanyStatus.HIDDEN:
            raise HiddenCompanyException
        return instance

    async def create_company(self, company: CompanyBase, user_uuid: uuid.UUID):
        company.owner_id = user_uuid
        async with self.uow as uow:
            existing_company = await uow.companies.get_by_field("name", company.name)
            if existing_company:
                logging.error("Company already exists.")
                raise DublicateCompanyException
            new_company = await uow.companies.create(Company(**company.model_dump()))
            await uow.memberships.create(
                Membership(
                    company_id=new_company.id,
                    user_id=new_company.owner_id,
                )
            )
            logging.info(f"Created new company:{new_company.id}")
            return new_company

    async def delete_company(self, company_id: str, user_uuid: uuid.UUID):
        async with self.uow as uow:
            existing_company = await self.get_company(company_id, user_uuid)
            await uow.companies.delete(existing_company.id)
            logging.info(f"Deleted company:{company_id}")

    async def update_company(
        self, company_uuid: str, data: CompanyUpdate, user_uuid: uuid.UUID
    ):
        async with self.uow as uow:
            existing_company = await self.get_company(company_uuid, user_uuid)
            updated_company = await uow.companies.update(
                existing_company.id, data.model_dump(exclude_unset=True)
            )
            logging.info(f"Updated company:{updated_company.id}")
            return updated_company

    async def change_visibility(self, company_uuid: str, user_uuid: uuid.UUID):
        company = await self.get_company(company_uuid, user_uuid)
        new_status = (
            CompanyStatus.VISIBLE
            if company.status == CompanyStatus.HIDDEN
            else CompanyStatus.HIDDEN
        )
        async with self.uow as uow:
            updated_company = await uow.companies.update(
                company.id, {"status": new_status}
            )
        return updated_company
