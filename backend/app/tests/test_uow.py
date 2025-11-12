from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker

from app.db.repository import QuizResultRepository
from app.db.repository.answer import AnswerRepository
from app.db.repository.company import CompanyRepository
from app.db.repository.invitation import InvitationRepository
from app.db.repository.membership import MembershipRepository
from app.db.repository.notifications import NotificationsRepository
from app.db.repository.question import QuestionRepository
from app.db.repository.quiz import QuizRepository
from app.db.repository.quiz_attempts import QuizAttemptsRepository
from app.db.repository.user import UserRepository

TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"

engine_test = create_async_engine(TEST_DATABASE_URL, future=True, echo=True)

TestingSessionLocal = sessionmaker(
    engine_test, expire_on_commit=False, class_=AsyncSession
)


async def override_get_db():
    async with TestingSessionLocal() as session:
        yield session


class TestUnitOfWork:
    async def __aenter__(self):
        self.session = TestingSessionLocal()
        self.users = UserRepository(self.session)
        self.companies = CompanyRepository(self.session)
        self.invitations = InvitationRepository(self.session)
        self.memberships = MembershipRepository(self.session)
        self.questions = QuestionRepository(self.session)
        self.answers = AnswerRepository(self.session)
        self.quizzes = QuizRepository(self.session)
        self.attempts = QuizAttemptsRepository(self.session)
        self.results = QuizResultRepository(self.session)
        self.notifications = NotificationsRepository(self.session)
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if exc_type:
            await self.session.rollback()
        else:
            await self.session.commit()
        await self.session.aclose()
