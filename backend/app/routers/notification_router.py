from fastapi import APIRouter, Depends

from app.dependencies import get_current_user, get_notification_service
from app.models import User
from app.schemas.notifications_schema import (
    ListNotificationsResponse,
    NotificationResponse,
)
from app.services import NotificationService

router = APIRouter(
    prefix="/notification",
    tags=["Notification"],
)


@router.get(
    "/",
    description="Get notifications",
    response_model=ListNotificationsResponse,
    status_code=200,
)
async def get_notifications(
    user: User = Depends(get_current_user),
    notification_service: NotificationService = Depends(get_notification_service),
):
    return await notification_service.get_notifications(user.id)


@router.post(
    "/read/{notification_id}",
    description="Mark notification as read",
    status_code=200,
    response_model=NotificationResponse,
)
async def mark_notification_as_read(
    notification_id: str,
    user: User = Depends(get_current_user),
    notification_service: NotificationService = Depends(get_notification_service),
):
    return await notification_service.read_notification(notification_id)
