import pytest
from starlette.testclient import TestClient

from app.main import app
from app.schemas import SignUpRequest, SignInRequest
from app.services import UserService, AuthService
from app.tests.test_uow import TestUnitOfWork

client = TestClient(app)


@pytest.mark.asyncio
async def test_get_access_token_for_request(setup_db):
    async with TestUnitOfWork() as uow:
        data = SignUpRequest(
            first_name="test",
            last_name="test",
            email="abca123@gmail.com",
            password="lolka901",
            password_confirm="lolka901",
        )
        user_service = UserService(uow)
        user = await user_service.create_user(data)
    assert user.id is not None
    sign_in_request = SignInRequest(
        email="abca123@gmail.com",
        password="lolka901",
    )
    auth_service = AuthService()
    token = await auth_service.get_access_token_for_request(
        sign_in_request, user_service
    )
    assert token is not None


@pytest.mark.asyncio
async def test_get_exception(setup_db):
    async with TestUnitOfWork() as uow:
        data = SignUpRequest(
            first_name="test",
            last_name="test",
            email="abca11223@gmail.com",
            password="lolka901",
            password_confirm="lolka901",
        )
        user_service = UserService(uow)
        user = await user_service.create_user(data)
    assert user.id is not None
    sign_in_request = SignInRequest(
        email="abca1123@gmail.com",
        password="lolka901",
    )
    auth_service = AuthService()
    with pytest.raises(Exception):
        token = await auth_service.get_access_token_for_request(
            sign_in_request, user_service
        )
