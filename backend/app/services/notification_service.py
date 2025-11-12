import uuid

from app.db import UnitOfWork
from app.utils.enums import NotificationStatus
from app.utils.exceptions import ModelDoesntExistException, InvalidIdException


class NotificationService:
    def __init__(self, uow: UnitOfWork):
        self.uow = uow

    async def get_notifications(self, user_id: uuid.UUID):
        async with self.uow as uow:
            return await uow.notifications.get_notifications(user_id)

    async def read_notification(self, notification_id: str, user_id: uuid.UUID):
        try:
            notification_id = uuid.UUID(notification_id)
        except ValueError:
            raise InvalidIdException
        async with self.uow as uow:
            notification = await uow.notifications.get_by_field("id", notification_id)
            if not notification:
                raise ModelDoesntExistException
            if notification.user_id != user_id:
                raise InvalidIdException
            notification.status = NotificationStatus.READ.value
            return notification
