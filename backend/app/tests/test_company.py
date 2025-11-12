import pytest
from starlette.testclient import TestClient

from app.dependencies import get_db_dependency
from app.main import app
from app.models import Company
from app.schemas import CompanyBase, CompanyList, CompanyUpdate
from app.schemas import SignUpRequest
from app.services import CompanyService
from app.tests.test_uow import override_get_db, TestUnitOfWork
from app.utils.enums import CompanyStatus

client = TestClient(app)


app.dependency_overrides[get_db_dependency] = override_get_db


@pytest.mark.asyncio
async def test_get_companies():
    async with TestUnitOfWork() as uow:
        user_data = SignUpRequest(
            first_name="test",
            last_name="test",
            email="abc@gmail.com",
            password="lolka901",
            password_confirm="lolka901",
        )
        user = await uow.users.create_user(user_data)
        company_data = CompanyBase(
            name="asdasd",
            description="10 characters",
            owner_id=user.id,
            owner=user,
            status=CompanyStatus.VISIBLE,
        )
        company = await uow.companies.create(Company(**company_data.model_dump()))
        orm_companies = await uow.companies.get_companies(1, 10)
        companies = CompanyList(companies=orm_companies)
    assert companies.companies[0].name == company.name


@pytest.mark.asyncio
async def test_delete_company():
    async with TestUnitOfWork() as uow:
        user_data = SignUpRequest(
            first_name="test",
            last_name="test",
            email="abcdddd@gmail.com",
            password="lolka901",
            password_confirm="lolka901",
            auth0id="",
        )
        user = await uow.users.create_user(user_data)
        _user = await uow.users.get_by_id(user.id)
        company_data = CompanyBase(
            name="asdasad",
            description="10 characters",
            owner_id=user.id,
            owner=_user,
            status=CompanyStatus.VISIBLE,
        )
        company = await uow.companies.create(Company(**company_data.model_dump()))
        company_id = company.id
        await uow.companies.delete(company_id)
        _company = await uow.companies.get_by_id(company_id)
        assert _company is None


@pytest.mark.asyncio
async def test_get_exception():
    async with TestUnitOfWork() as uow:
        user1_data = SignUpRequest(
            first_name="test",
            last_name="test",
            email="abc123@gmail.com",
            password="lolka901",
            password_confirm="lolka901",
            auth0id="",
        )
        user1 = await uow.users.create_user(user1_data)
        user2_data = SignUpRequest(
            first_name="test",
            last_name="test",
            email="a123bcad@gmail.com",
            password="lolka901",
            password_confirm="lolka901",
            auth0id="",
        )
        user2 = await uow.users.create_user(user2_data)
        company_data = CompanyBase(
            name="asdasddd",
            description="10 characters",
            owner_id=user1.id,
            owner=user1,
            status=CompanyStatus.VISIBLE,
        )
        company = await uow.companies.create(Company(**company_data.model_dump()))
        with pytest.raises(Exception):
            await uow.companies.get_company(company.id, user2.id)


@pytest.mark.asyncio
async def test_changed_visibility():
    async with TestUnitOfWork() as uow:
        user_data = SignUpRequest(
            first_name="test",
            last_name="test",
            email="abcsddddd@gmail.com",
            password="lolka901",
            password_confirm="lolka901",
            auth0id="",
        )
        user = await uow.users.create_user(user_data)
        _user = await uow.users.get_by_id(user.id)
        company_data = CompanyBase(
            name="asdasad",
            description="10 characters",
            owner_id=user.id,
            owner=_user,
            status=CompanyStatus.VISIBLE,
        )
        company = await uow.companies.create(Company(**company_data.model_dump()))
        company_service: CompanyService = CompanyService(uow)
        company = await company_service.change_visibility(str(company.id), user.id)
        _company = await uow.companies.get_company(company.id)
        assert _company.status == CompanyStatus.HIDDEN


@pytest.mark.asyncio
async def test_updated_company():
    async with TestUnitOfWork() as uow:
        user_data = SignUpRequest(
            first_name="test",
            last_name="test",
            email="abcddddd@gmail.com",
            password="lolka901",
            password_confirm="lolka901",
            auth0id="",
        )
        user = await uow.users.create_user(user_data)
        _user = await uow.users.get_by_id(user.id)
        company_data = CompanyBase(
            name="asdasadds",
            description="10 characters",
            owner_id=user.id,
            owner=_user,
            status=CompanyStatus.VISIBLE,
        )
        company = await uow.companies.create(Company(**company_data.model_dump()))
        company_service: CompanyService = CompanyService(uow)
        update_data: CompanyUpdate = CompanyUpdate(name="new_name")
        company = await company_service.update_company(
            str(company.id), update_data, user.id
        )
        _company = await uow.companies.get_company(company.id)
        assert _company.name == "new_name"


@pytest.mark.asyncio
async def test_create_company():
    async with TestUnitOfWork() as uow:
        user_data = SignUpRequest(
            first_name="test",
            last_name="test",
            email="abcdsddd@gmail.com",
            password="lolka901",
            password_confirm="lolka901",
            auth0id="",
        )
        user = await uow.users.create_user(user_data)
        _user = await uow.users.get_by_id(user.id)
        company_data = CompanyBase(
            name="asdasaasdd",
            description="10 characters",
            owner_id=user.id,
            owner=_user,
            status=CompanyStatus.VISIBLE,
        )
        company = await uow.companies.create(Company(**company_data.model_dump()))
        assert company is not None


@pytest.mark.asyncio
async def test_get_company():
    async with TestUnitOfWork() as uow:
        user_data = SignUpRequest(
            first_name="test",
            last_name="test",
            email="abcadddd@gmail.com",
            password="lolka901",
            password_confirm="lolka901",
            auth0id="",
        )
        user = await uow.users.create_user(user_data)
        _user = await uow.users.get_by_id(user.id)
        company_data = CompanyBase(
            name="My Company",
            description="10 characters",
            owner_id=user.id,
            owner=_user,
            status=CompanyStatus.VISIBLE,
        )
        company = await uow.companies.create(Company(**company_data.model_dump()))
        company_service: CompanyService = CompanyService(uow)
        _company = await company_service.get_company(str(company.id), user.id)
        assert _company.name == "My Company"
