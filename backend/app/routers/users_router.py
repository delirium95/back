from fastapi import APIRouter, Query, Depends
from fastapi.security import HTTPBearer
from starlette import status
from starlette.responses import RedirectResponse

from app.dependencies import (
    get_user_service,
    get_current_user,
)
from app.models import User
from app.schemas import (
    UsersListResponse,
    UserDetailResponse,
    SignUpRequest,
    UserUpdateRequest,
)
from app.services.user_service import UserService

router = APIRouter(
    prefix="/users",
    tags=["Users"],
)
http_bearer = HTTPBearer()


@router.get(
    "/",
    response_model=UsersListResponse,
    status_code=status.HTTP_200_OK,
    description="Get users list",
)
async def get_users_list(
    page_number: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    user_service: UserService = Depends(get_user_service),
):
    return await user_service.get_users_list(page_number, page_size)


@router.get(
    "/{user_uuid}",
    response_model=UserDetailResponse,
    status_code=status.HTTP_200_OK,
    description="Get user by id",
)
async def get_user_by_id(
    user_uuid: str, user_service: UserService = Depends(get_user_service)
):
    return await user_service.get_user(user_uuid)


@router.post(
    "/",
    response_model=UserDetailResponse,
    status_code=status.HTTP_201_CREATED,
    description="Create new user",
)
async def create_user(
    data: SignUpRequest, user_service: UserService = Depends(get_user_service)
):
    return await user_service.create_user(data)


@router.patch(
    "/update",
    response_model=UserDetailResponse,
    status_code=status.HTTP_200_OK,
    description="Update user by id",
)
async def update_user(
    data: UserUpdateRequest,
    user: User = Depends(get_current_user),
    user_service: UserService = Depends(get_user_service),
):
    return await user_service.update_user(user.id, data)


@router.delete("/delete")
async def delete_user(
    user: User = Depends(get_current_user),
    user_service: UserService = Depends(get_user_service),
):
    await user_service.delete_user(user.id)
    return RedirectResponse("/")
