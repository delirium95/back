import logging
import uuid

import requests

from app.core import app_settings
from app.db import UnitOfWork
from app.models import User
from app.schemas import (
    UsersListResponse,
    UserDetailResponse,
    SignUpRequest,
    UserUpdateRequest,
)
from app.utils import HashUtil
from app.utils.exceptions import (
    DublicateMailException,
    InvalidIdException,
    UserNotExistException,
)


class UserService:
    def __init__(self, uow: UnitOfWork):
        self.uow = uow

    async def get_users_list(self, page_number, page_size) -> UsersListResponse:
        async with self.uow as uow:
            orm_users = await uow.users.get_list(page_number, page_size)
        logging.info(f"Retrieved users list length:{len(orm_users)}")
        return UsersListResponse(users=orm_users)

    async def get_user(self, user_id: str) -> UserDetailResponse:
        try:
            user_uuid = uuid.UUID(user_id)
        except ValueError:
            logging.error(f"Invalid id: {user_id}")
            raise InvalidIdException
        async with self.uow as uow:
            orm_user = await uow.users.get_by_id(user_uuid)
            if not orm_user:
                logging.error(f"User with id {user_id} not found")
                raise UserNotExistException
        logging.info(f"Retrieving user with id:{user_id}")
        return UserDetailResponse(
            id=orm_user.id, email=orm_user.email, full_name=orm_user.full_name
        )

    async def create_user(self, data: SignUpRequest) -> UserDetailResponse:
        async with self.uow as uow:
            if not hasattr(User, "email"):
                logging.error("This attribute doesn't exist in User model.")
                raise AttributeError(
                    "User model must have email field to use this service"
                )
            user = await uow.users.get_by_field("email", data.email)
            if user:
                raise DublicateMailException
            data.password = HashUtil.get_hashed_password(data.password)
            new_user = await uow.users.create_user(data)
            logging.info(f"Created new user:{new_user.id}")
        return UserDetailResponse(
            id=new_user.id, email=new_user.email, full_name=new_user.full_name
        )

    async def create_user_auth0(self, data: User):
        async with self.uow as uow:
            user = await uow.users.get_by_field("email", data.email)
            if user:
                raise DublicateMailException
            new_user = await uow.users.create(data)
            logging.info(f"Created new user from auth0:{new_user.id}")
        return UserDetailResponse(
            id=new_user.id, email=new_user.email, full_name=new_user.full_name
        )

    async def update_user(
        self, user_id: uuid.UUID, data: UserUpdateRequest, jwt_token
    ) -> UserDetailResponse:
        if data.password:
            data.password = HashUtil.get_hashed_password(data.password)
        async with self.uow as uow:
            user = await uow.users.get_by_id(user_id)
            if not user:
                logging.error(f"User with id {user_id} not found")
                raise UserNotExistException
            if user.auth0id is not None:
                await self.update_auth0_user(data, user, jwt_token)
            data = data.model_dump(exclude_unset=True)
            existing_user = await uow.users.update(user_id, data)
        logging.info(f"Updated user:{existing_user.id}")
        return UserDetailResponse(
            id=existing_user.id,
            email=existing_user.email,
            full_name=existing_user.full_name,
        )

    async def get_user_by_field(self, field: str, value: str) -> UserDetailResponse:
        if not hasattr(User, field):
            logging.error(f"This attribute doesn't exist in User model: {field}")
            raise AttributeError(
                f"User model must have {field} field to use this service"
            )
        async with self.uow as uow:
            user = await uow.users.get_by_field(field, value)
        if not user:
            logging.error(f"User with {field} {value} not found")
            raise UserNotExistException()
        return UserDetailResponse(
            id=user.id, email=user.email, full_name=user.full_name
        )

    async def check_password(self, user_uuid: uuid.UUID, password: str):
        async with self.uow as uow:
            user = await uow.users.get_by_id(user_uuid)
        if HashUtil.verify_password(password, user.password):
            return True
        return False

    async def delete_user(self, user_uuid: uuid.UUID, jwt_token) -> None:
        async with self.uow as uow:
            user = await uow.users.get_by_id(user_uuid)
            if not user:
                logging.error(f"User with id {user_uuid} not found")
                raise UserNotExistException()
            if user.auth0id is not None:
                await self.delete_auth0_user(user, jwt_token)
            await uow.users.delete(user_uuid)
        logging.info(f"Deleted user:{user_uuid}")

    async def delete_auth0_user(self, user: User, jwt_token: str):
        delete_request = requests.delete(
            f"{app_settings.auth.auth0_audience}/users/{user.auth0id}",
            headers={"Authorization": f"Bearer {jwt_token}"},
        )

    async def update_auth0_user(
        self, data: UserUpdateRequest, user: User, jwt_token: str
    ):
        user = await self.update_user(user.id, data)
        update_json = {
            "given_name": data.first_name if data.first_name else None,
            "family_name": data.last_name if data.last_name else None,
            "password": data.password if data.password else None,
            "connection": f"{app_settings.auth.db_connection}",
        }
        update_request = requests.patch(
            f"{app_settings.auth.auth0_audience}/users/{user.auth0id}",
            headers={"Authorization": f"Bearer {jwt_token}"},
            json=update_json,
        )
        return user
