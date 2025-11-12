from fastapi import APIRouter, Depends
from fastapi.security import HTTPBearer
from starlette import status

from app.dependencies import (
    get_auth_service,
    get_user_service,
    get_current_user,
)
from app.schemas import SignInRequest, UserDetailResponse

router = APIRouter(
    prefix="/auth",
    tags=["Auth"],
)
http_bearer = HTTPBearer()


@router.post("/login", status_code=status.HTTP_200_OK, description="User sign in")
async def login(
    data: SignInRequest,
    auth_service=Depends(get_auth_service),
    user_service=Depends(get_user_service),
):
    return await auth_service.get_access_token_for_request(data, user_service)


@router.get(
    "/me",
    response_model=UserDetailResponse,
    status_code=status.HTTP_200_OK,
    description="Get current user",
)
async def get_user_profile(user=Depends(get_current_user)):
    return user


@router.get("/api/login")
async def auth0_login(auth_service=Depends(get_auth_service)):
    return await auth_service.get_auth_code()


@router.get("/api/token")
async def get_access_token(
    code: str,
    auth_service=Depends(get_auth_service),
    user_service=Depends(get_user_service),
):
    return await auth_service.get_auth0_token(code, user_service)


@router.get("/api/me")
async def get_auth0_user_profile(user=Depends(get_current_user)):
    return user
