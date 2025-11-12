from datetime import datetime

from fastapi import Depends

from app.dependencies import get_uow
from app.main import scheduler
from app.models.notifications import Notification
from app.utils.enums import NotificationStatus


@scheduler.scheduled_job("cron", hour=0, minute=0)
async def notificate_users(uow=Depends(get_uow)):
    async with uow:
        users = await uow.users.get_users()
        for user in users:
            memberships = await uow.memberships.get_membership_by_user_id(user.id)
            for membership in memberships:
                company_id = membership.company_id
                quizzes = await uow.quizzes.get_company_quizzes(company_id)
                for quiz in quizzes:
                    last_attempt = await uow.attempts.get_last_attempt(quiz.id, user.id)
                    if not last_attempt or (
                        datetime.now() - last_attempt
                    ).total_seconds() > (24 * 3600):
                        notification = Notification(
                            user_id=user.id,
                            status=NotificationStatus.UNREAD.value,
                            message=f"Please complete quiz '{quiz.title}' again.",
                        )
                        await uow.notifications.create(notification)
