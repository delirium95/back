import pytest

from app.cron import notificate_users
from app.tests.test_uow import TestUnitOfWork
from app.utils.enums import NotificationStatus


@pytest.mark.asyncio
async def test_notificate_users(setup_quiz_and_play):
    user = setup_quiz_and_play[1]
    uow = TestUnitOfWork()
    await notificate_users(uow=uow)
    async with uow:
        notifications = await uow.notifications.get_notifications(user.id)
        assert len(notifications) > 0
        assert notifications[0].status == NotificationStatus.UNREAD.value
