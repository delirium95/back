import pytest
from starlette.testclient import TestClient

from app.dependencies import get_db_dependency
from app.main import app
from app.schemas import SignUpRequest, UserUpdateRequest
from app.tests.test_uow import TestUnitOfWork, override_get_db

client = TestClient(app)


app.dependency_overrides[get_db_dependency] = override_get_db


@pytest.mark.asyncio
async def test_get_users():
    async with TestUnitOfWork() as uow:
        data = SignUpRequest(
            first_name="test",
            last_name="test",
            email="abc@gmail.com",
            password="lolka901",
            password_confirm="lolka901",
        )
        user = await uow.users.create_user(data)
        orm_users = await uow.users.get_list(1, 10)
    assert orm_users[0].first_name == "test"


@pytest.mark.asyncio
async def test_create_user():
    async with TestUnitOfWork() as uow:
        data = SignUpRequest(
            first_name="test",
            last_name="test",
            email="abca@gmail.com",
            password="lolka901",
            password_confirm="lolka901",
        )
        user = await uow.users.create_user(data)
    assert user.id is not None


@pytest.mark.asyncio
async def test_get_user_by_id():
    async with TestUnitOfWork() as uow:
        data = SignUpRequest(
            first_name="test",
            last_name="test",
            email="abcd@gmail.com",
            password="lolka901",
            password_confirm="lolka901",
        )
        user = await uow.users.create_user(data)
        _user = await uow.users.get_by_id(user.id)
    assert user.id is not None
    assert _user.first_name == user.first_name


@pytest.mark.asyncio
async def test_update_user():
    async with TestUnitOfWork() as uow:
        sign_up_data = SignUpRequest(
            first_name="test",
            last_name="test",
            email="abcqwe@gmail.com",
            password="lolka901",
            password_confirm="lolka901",
        )
        update_data = UserUpdateRequest(first_name="changed", last_name="changed")
        user = await uow.users.create_user(sign_up_data)
        user = await uow.users.update(user.id, update_data.__dict__)
    assert user.first_name == "changed"


@pytest.mark.asyncio
async def test_delete_user():
    async with TestUnitOfWork() as uow:
        sign_up_data = SignUpRequest(
            first_name="test",
            last_name="test",
            email="abcdas@gmail.com",
            password="lolka901",
            password_confirm="lolka901",
        )
        user = await uow.users.create_user(sign_up_data)
        user_uuid = user.id
        await uow.users.delete(user_uuid)
        _user = await uow.users.get_by_id(user_uuid)
        assert _user is None
