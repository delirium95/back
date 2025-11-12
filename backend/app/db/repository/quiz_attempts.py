import uuid

from sqlalchemy import select, func, and_, literal_column, DateTime, cast
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.db.repository.base import BaseRepository
from app.models import User
from app.models.membership import Membership
from app.models.quiz_attempt import QuizAttempt


class QuizAttemptsRepository(BaseRepository[QuizAttempt]):
    def __init__(self, session: AsyncSession):
        super().__init__(session=session, model=QuizAttempt)

    async def get_quiz_attempt(self, quiz_attempt_uuid: uuid.UUID):
        stmt = (
            select(self.model)
            .where(self.model.id == quiz_attempt_uuid)
            .options(
                selectinload(self.model.quiz),
                selectinload(self.model.user),
                selectinload(self.model.quiz_results),
            )
        )
        result = await self.session.execute(stmt)
        return result.scalars().first()

    async def get_user_quiz_attempts(
        self, user_uuid: uuid.UUID, company_uuid: uuid.UUID
    ):
        stmt = (
            select(self.model)
            .where(self.model.user_id == user_uuid)
            .where(self.model.quiz.has(company_id=company_uuid))
            .options(
                selectinload(self.model.quiz_results),
            )
        )
        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def get_company_users_quiz_attempts(self, company_uuid: uuid.UUID):
        stmt = (
            select(self.model)
            .where((self.model.quiz.has(company_id=company_uuid)))
            .join(Membership, self.model.user_id == Membership.user_id)
            .options(
                selectinload(self.model.quiz_results), selectinload(self.model.quiz)
            )
        )
        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def get_results_for_quiz(self, quiz_uuid: uuid.UUID):
        stmt = (
            select(self.model)
            .where(self.model.quiz_id == quiz_uuid)
            .options(selectinload(self.model.quiz_results))
            .options(selectinload(self.model.quiz))
        )
        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def get_score_within_a_company(
        self, user_uuid: uuid.UUID, company_uuid: uuid.UUID
    ):
        stmt = select(func.avg(self.model.score)).where(
            and_(
                self.model.user_id == user_uuid,
                self.model.quiz.has(company_id=company_uuid),
            )
        )

        result = await self.session.execute(stmt)
        total_score = result.scalar()
        return total_score

    async def get_total_average_score(self, user_uuid: uuid.UUID):
        stmt = select(func.avg(self.model.score)).where(self.model.user_id == user_uuid)
        result = await self.session.execute(stmt)
        total_score = result.scalar()
        return total_score

    async def get_weekly_quiz_attempts_by_user(self, user_id: uuid.UUID):
        stmt = (
            select(
                self.model.quiz_id,
                func.avg(self.model.score).label("avg_score"),
                cast(
                    func.date_trunc("week", self.model.attempt_continued), DateTime
                ).label("week_start"),
            )
            .where(self.model.user_id == user_id)
            .group_by(self.model.quiz_id, literal_column("week_start"))
            .order_by(literal_column("week_start"))
        )
        result = await self.session.execute(stmt)
        return result.all()

    async def get_average_score_and_quiz(self, user_id: uuid.UUID):
        stmt = (
            select(
                self.model.quiz_id,
                func.date_trunc("week", self.model.attempt_created).label("week_start"),
                func.avg(self.model.score).label("avg_score"),
            )
            .where(self.model.user_id == user_id)
            .group_by(self.model.quiz_id, literal_column("week_start"))
            .order_by(self.model.quiz_id, literal_column("week_start"))
        )
        result = await self.session.execute(stmt)
        return result.all()

    async def get_finished_attempts(self, user_id: uuid.UUID):
        stmt = (
            select(
                self.model.quiz_id,
                func.max(self.model.attempt_finished).label("last_completed_at"),
            )
            .where(self.model.user_id == user_id, self.model.is_completed == True)
            .group_by(self.model.quiz_id)
            .order_by(func.max(self.model.attempt_finished).desc())
        )
        result = await self.session.execute(stmt)
        return result.all()

    async def get_company_users_weekly_scores(self, user_ids: list[uuid.UUID]):
        stmt = (
            select(
                self.model.user_id,
                self.model.quiz_id,
                cast(
                    func.date_trunc("week", self.model.attempt_continued), DateTime
                ).label("week_start"),
                func.avg(self.model.score).label("avg_score"),
            )
            .where(self.model.user_id.in_(user_ids))
            .group_by(
                self.model.user_id, self.model.quiz_id, literal_column("week_start")
            )
            .order_by(literal_column("week_start"))
        )
        result = await self.session.execute(stmt)
        return result.all()

    async def get_users_and_timestamps(self, company_uuid):
        stmt = (
            select(
                self.model.user,
                func.max(self.model.attempt_continued).label("last_attempt"),
            )
            .join(User.memberships)
            .where(Membership.company_id == company_uuid)
            .group_by(self.model.user)
        )

        result = await self.session.execute(stmt)
        return result.all()

    async def get_last_attempt(self, quiz_id, user_id):
        stmt = select(func.max(self.model.attempt_finished)).where(
            (self.model.quiz_id == quiz_id) & (self.model.user_id == user_id)
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()
