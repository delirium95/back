import asyncio
import pickle

import pytest
import redis.asyncio as aioredis

from app.core import app_settings
from app.db import Base
from app.models import Company
from app.schemas import (
    UserAttempt,
    ReceivedAnswers,
    QuestionCreate,
    QuizCreate,
    CompanyBase,
    SignUpRequest,
    AnswerCreate,
)
from app.tests.test_uow import TestUnitOfWork, engine_test
from app.utils.enums import CompanyStatus


@pytest.fixture
async def redis_client():
    client = aioredis.from_url(app_settings.redis.redis_url, db=0)
    yield client
    await client.aclose()


@pytest.fixture(scope="module", autouse=True)
async def setup_db():
    async with engine_test.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with engine_test.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest.mark.asyncio
async def test_redis_client(redis_client):
    try:
        await redis_client.ping()
        print("Connected")
    except Exception as e:
        print(f"Connection failed: {e}")


@pytest.mark.asyncio
async def test_redis_async(redis_client):
    async def ping_task(n):
        pong = await redis_client.ping()
        assert pong is True
        print(f"Ping {n} successful")

    await asyncio.gather(ping_task(1), ping_task(2), ping_task(3))


@pytest.mark.asyncio
async def test_redis_client_methods(redis_client):
    await redis_client.set("foo", "bar")
    result = await redis_client.get("foo")
    assert result.decode() == "bar"
    await redis_client.delete("foo")
    assert await redis_client.get("foo") is None


@pytest.mark.asyncio
async def test_redis_for_caching_objects(redis_client, setup_db):
    async with TestUnitOfWork() as uow:
        user_data = SignUpRequest(
            first_name="test",
            last_name="test",
            email="abqqqc@gmail.com",
            password="lolka901",
            password_confirm="lolka901",
        )
        user = await uow.users.create_user(user_data)
        company_data = CompanyBase(
            name="mycompany",
            description="10 characters",
            owner_id=user.id,
            owner=user,
            status=CompanyStatus.VISIBLE,
        )
        company = await uow.companies.create(Company(**company_data.model_dump()))
        quiz_data = QuizCreate(
            title="MyQuiz",
            description="My quiz created for test",
            questions=[
                QuestionCreate(
                    title="Are you married?",
                    answers=[
                        AnswerCreate(title="Yes", is_correct=True),
                        AnswerCreate(title="No", is_correct=False),
                        AnswerCreate(
                            title="Maybe",
                            is_correct=False,
                        ),
                    ],
                )
            ],
            company_id=company.id,
        )
        quiz = await uow.quizzes.create_quiz(quiz_data)
        received_answers_data = ReceivedAnswers(
            answers=[
                UserAttempt(
                    question_id=quiz.questions[0].id,
                    answer_id=[quiz.questions[0].answers[0].id],
                )
            ]
        )
        quiz = await uow.quizzes.get_quiz(quiz.id)
        combined_data = {"quiz": quiz}
        redis_data = pickle.dumps(combined_data)
        await redis_client.set("Quiz:1:", redis_data)
        assert await redis_client.get("Quiz:1:") is not None
