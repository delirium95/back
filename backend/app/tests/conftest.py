from datetime import datetime

import pytest

from app.db import Base
from app.models import Invitation, QuizResult, QuizAttempt
from app.schemas import (
    SignUpRequest,
    CompanyBase,
    InvitationCreate,
    UserAttempt,
    ReceivedAnswers,
    AnswerCreate,
    QuestionCreate,
    QuizCreate,
)
from app.services import InvitationService, CompanyService, QuizService
from app.tests.test_uow import engine_test, TestUnitOfWork
from app.utils.enums import CompanyStatus, MembershipRequest


@pytest.fixture(scope="module", autouse=True)
async def setup_db():
    async with engine_test.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with engine_test.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest.fixture(scope="module")
async def uow():
    async with TestUnitOfWork() as uow:
        yield uow


@pytest.fixture(scope="module")
async def setup_data_invitation(uow):
    owner_data = SignUpRequest(
        first_name="test",
        last_name="test",
        email="aownerdds@gmail.com",
        password="lolka901",
        password_confirm="lolka901",
    )
    owner = await uow.users.create_user(owner_data)
    company_data = CompanyBase(
        name="asdasd",
        description="10 characters",
        owner_id=owner.id,
        status=CompanyStatus.VISIBLE,
    )
    company_service: CompanyService = CompanyService(uow)
    company = await company_service.create_company(company_data, owner.id)
    member_data = SignUpRequest(
        first_name="member",
        last_name="member",
        email="abc123ads@gmail.com",
        password="lolka901",
        password_confirm="lolka901",
    )
    member = await uow.users.create_user(member_data)
    invitation_data = InvitationCreate(
        company_id=company.id,
        receiver_id=member.id,
        sender_id=owner.id,
        type=MembershipRequest.INVITE.value,
    )
    invitation = await uow.invitations.create(
        Invitation(**invitation_data.model_dump())
    )
    invitation_service: InvitationService = InvitationService(uow)
    membership = await invitation_service.accept_invitation(
        str(invitation.id), member.id, company_service
    )
    company = await uow.companies.get_company(company.id)
    return (
        owner,
        company,
        member,
        invitation,
        membership,
        invitation_service,
        company_service,
    )


@pytest.fixture(scope="module")
async def setup_data_quiz(setup_data_invitation, uow):
    user, company = setup_data_invitation[0], setup_data_invitation[1]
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
    quiz_service = QuizService(uow)
    quiz = await quiz_service.create_quiz(quiz_data, str(company.id), user.id)
    _company = await uow.companies.get_company(company.id)
    return quiz, _company, user


@pytest.fixture(scope="module")
async def setup_data_play_quiz(setup_data_quiz, uow):
    quiz, company, user = setup_data_quiz
    received_answers_data = ReceivedAnswers(
        answers=[
            UserAttempt(
                question_id=quiz.questions[0].id,
                answer_id=[quiz.questions[0].answers[0].id],
            )
        ]
    )
    return received_answers_data, user, quiz, company


@pytest.fixture(scope="function")
async def setup_quiz_and_play(setup_data_play_quiz, uow):
    received_answers_data, user, quiz, company = setup_data_play_quiz
    score = 0
    question_ids = [q.question_id for q in received_answers_data.answers]
    questions = await uow.questions.get_by_ids(question_ids)
    q_map = {str(q.id): q for q in questions}

    for user_answer in received_answers_data.answers:
        q = q_map.get(str(user_answer.question_id))
        if not q:
            continue
        correct_answer_ids = {str(a.id) for a in q.answers if a.is_correct}
        user_answer_ids = {str(a_id) for a_id in user_answer.answer_id}
        if user_answer_ids == correct_answer_ids:
            score += 1

    quiz.frequency += 1
    answered_q_ids = {a.question_id for a in received_answers_data.answers}
    is_completed = answered_q_ids == {q.id for q in quiz.questions}
    attempt = await uow.attempts.create(
        QuizAttempt(
            score=score,
            quiz_id=quiz.id,
            user_id=user.id,
            is_completed=is_completed,
            attempt_finished=datetime.strptime(
                "2025-10-25 18:30:39", "%Y-%m-%d %H:%M:%S"
            ),
        )
    )
    quiz_result = await uow.results.create(
        QuizResult(
            user_answers=[
                {
                    "question_id": str(ans.question_id),
                    "answer_id": [str(a) for a in ans.answer_id],
                }
                for ans in received_answers_data.answers
            ],
            score=score,
            user_id=user.id,
            quiz_attempt_id=attempt.id,
        )
    )
    return quiz, user, attempt, quiz_result
