import logging

from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker

from app.core import app_settings
from app.db.repository import (
    AnswerRepository,
    CompanyRepository,
    InvitationRepository,
    MembershipRepository,
    QuestionRepository,
    QuizRepository,
    QuizAttemptsRepository,
    QuizResultRepository,
    UserRepository,
)
from app.db.repository.notifications import NotificationsRepository

engine = create_async_engine(app_settings.db.db_url)

AsyncSessionLocal = sessionmaker(
    bind=engine, class_=AsyncSession, expire_on_commit=False
)


class UnitOfWork:
    async def __aenter__(self):
        self.session = AsyncSessionLocal()
        self.users = UserRepository(self.session)
        self.companies = CompanyRepository(self.session)
        self.invitations = InvitationRepository(self.session)
        self.memberships = MembershipRepository(self.session)
        self.quizzes = QuizRepository(self.session)
        self.questions = QuestionRepository(self.session)
        self.answers = AnswerRepository(self.session)
        self.attempts = QuizAttemptsRepository(self.session)
        self.results = QuizResultRepository(self.session)
        self.notifications = NotificationsRepository(self.session)
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if exc_type:
            await self.session.rollback()
            logging.error(f"Error: {exc_val}, {exc_type}, {exc_tb}")
        else:
            await self.session.commit()
        await self.session.aclose()
