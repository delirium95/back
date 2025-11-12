import pytest

from app.services import NotificationService
from app.tests.test_uow import TestUnitOfWork
from app.utils.enums import NotificationStatus


@pytest.mark.asyncio
async def test_verify_notification(setup_data_quiz, uow):
    quiz, user = setup_data_quiz[0], setup_data_quiz[2]
    async with TestUnitOfWork() as uow:
        notification_service = NotificationService(uow)
        notifications = await notification_service.get_notifications(user.id)
        assert len(notifications) == 1
        notification = await notification_service.read_notification(
            str(notifications[0].id), user.id
        )
        assert notification.status == NotificationStatus.READ.value
