from contextlib import asynccontextmanager

from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.db.uow import AsyncSessionLocal, UnitOfWork
from app.services import (
    AuthService,
    InvitationService,
    QuizService,
    CompanyService,
    MembershipService,
    PlayQuizService,
    UserService,
)
from app.services.import_service import ImportService
from app.services.notification_service import NotificationService

http_bearer = HTTPBearer()


@asynccontextmanager
async def get_db_dependency():
    async with AsyncSessionLocal() as session:
        yield session


async def get_uow():
    async with UnitOfWork() as uow:
        yield uow


async def get_user_service(uow: UnitOfWork = Depends(get_uow)):
    yield UserService(uow=uow)


async def get_auth_service():
    yield AuthService()


async def get_company_service(uow: UnitOfWork = Depends(get_uow)):
    yield CompanyService(uow=uow)


async def get_invitation_service(uow: UnitOfWork = Depends(get_uow)):
    yield InvitationService(uow=uow)


async def get_membership_service(uow: UnitOfWork = Depends(get_uow)):
    yield MembershipService(uow=uow)


async def get_quiz_service(uow: UnitOfWork = Depends(get_uow)):
    yield QuizService(uow=uow)


async def get_play_quiz_service(uow: UnitOfWork = Depends(get_uow)):
    yield PlayQuizService(uow=uow)


async def get_notification_service(uow: UnitOfWork = Depends(get_uow)):
    yield NotificationService(uow=uow)


async def get_import_service(uow: UnitOfWork = Depends(get_uow)):
    yield ImportService(uow=uow)


async def get_current_user(
    token: HTTPAuthorizationCredentials = Depends(http_bearer),
    auth_service: AuthService = Depends(get_auth_service),
    user_service: UserService = Depends(get_user_service),
):
    try:
        user_email = await auth_service.verify_token(token)
        user = await user_service.get_user_by_field(field="email", value=user_email)
        return user
    except Exception:
        token = token.credentials
        try:
            payload = await auth_service.verify_auth0_token(token)
            auth0_id = payload.get("sub:")
            if auth0_id is None:
                raise HTTPException(status_code=400, detail="Bad request")
            user = await user_service.get_user_by_field(field="auth0id", value=auth0_id)
        except Exception:
            raise HTTPException(status_code=400, detail="Bad request")
        return user
