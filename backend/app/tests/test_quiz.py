import pytest

from app.schemas import (
    QuestionCreate,
    QuizUpdate,
    QuestionUpdate,
    AnswerUpdate,
)
from app.schemas.answer_schema import AnswerCreate
from app.services import (
    QuizService,
    MembershipService,
)


@pytest.mark.asyncio
async def test_create_quiz(setup_data_quiz):
    quiz = setup_data_quiz[0]
    _company = setup_data_quiz[1]
    assert quiz is not None
    assert _company.quizzes[0].id == quiz.id
    assert quiz.questions is not None
    assert quiz.questions[0].title == "Are you married?"
    assert len(quiz.questions[0].answers) == 3


@pytest.mark.asyncio
async def test_update_quiz(setup_data_quiz, uow):
    quiz = setup_data_quiz[0]
    _company = setup_data_quiz[1]
    update_data = QuizUpdate(
        id=quiz.id,
        title="MyQuizzzz123",
        description="My quiz created for test123",
    )
    await uow.quizzes.update_quiz(quiz, update_data)
    _quiz = await uow.quizzes.get_quiz(quiz.id)
    assert _quiz.title == "MyQuizzzz123"


@pytest.mark.asyncio
async def test_get_quizzes(setup_data_quiz, uow):
    quiz = setup_data_quiz[0]
    _company = setup_data_quiz[1]
    quiz_service = QuizService(uow)
    quizzes = await quiz_service.get_quizzes(str(_company.id), 1, 10)
    assert quizzes.items is not None


@pytest.mark.asyncio
async def test_add_question(setup_data_quiz, uow):
    quiz = setup_data_quiz[0]
    _company = setup_data_quiz[1]
    user = setup_data_quiz[2]
    question_data = QuestionCreate(
        title="Are you a boogie man?",
        answers=[
            AnswerCreate(title="Yes", is_correct=True),
            AnswerCreate(title="No", is_correct=False),
            AnswerCreate(
                title="Maybe",
                is_correct=False,
            ),
        ],
    )
    quiz_service = QuizService(uow)
    await quiz_service.add_question(
        str(_company.id), str(quiz.id), user.id, question_data
    )
    quiz = await quiz_service.get_quiz(str(quiz.id))
    assert quiz.questions is not None
    assert len(quiz.questions) == 2


@pytest.mark.asyncio
async def test_add_answer(setup_data_quiz, uow):
    quiz = setup_data_quiz[0]
    _company = setup_data_quiz[1]
    user = setup_data_quiz[2]
    answer_data = AnswerCreate(title="Probably", is_correct=True)
    quiz_service = QuizService(uow)
    question_id = str(quiz.questions[0].id)
    answer = await quiz_service.add_answer(
        str(_company.id), str(quiz.id), user.id, question_id, answer_data
    )
    assert answer is not None
    quiz = await quiz_service.get_quiz(str(quiz.id))
    assert len(quiz.questions[0].answers) == 4


@pytest.mark.asyncio
async def test_remove_question(setup_data_quiz, uow):
    quiz = setup_data_quiz[0]
    _company = setup_data_quiz[1]
    user = setup_data_quiz[2]
    question_id = str(quiz.questions[0].id)
    quiz_service = QuizService(uow)
    await quiz_service.remove_question(
        str(_company.id), str(quiz.id), user.id, question_id
    )
    quiz = await quiz_service.get_quiz(str(quiz.id))
    assert len(quiz.questions) == 1


@pytest.mark.asyncio
async def test_edit_question(setup_data_quiz, uow):
    quiz = setup_data_quiz[0]
    _company = setup_data_quiz[1]
    user = setup_data_quiz[2]
    quiz_service = QuizService(uow)
    quiz = await quiz_service.get_quiz(str(quiz.id))
    question_id = str(quiz.questions[0].id)
    question_data = QuestionUpdate(
        title="Are you a boogie man?",
    )
    _question = await quiz_service.edit_question(
        str(_company.id), str(quiz.id), user.id, question_id, question_data
    )
    quiz = await quiz_service.get_quiz(str(quiz.id))


@pytest.mark.asyncio
async def test_edit_answer(setup_data_quiz, uow):
    quiz = setup_data_quiz[0]
    _company = setup_data_quiz[1]
    user = setup_data_quiz[2]
    quiz_service = QuizService(uow)
    quiz = await quiz_service.get_quiz(str(quiz.id))
    question_id = str(quiz.questions[0].id)
    answer_id = str(quiz.questions[0].answers[0].id)
    answer_data = AnswerUpdate(title="Probably", is_correct=True)
    await quiz_service.edit_answer(
        str(_company.id), str(quiz.id), user.id, question_id, answer_id, answer_data
    )
    quiz = await quiz_service.get_quiz(str(quiz.id))
    assert quiz.questions[0].answers[0].title == "Probably"


@pytest.mark.asyncio
async def test_remove_answer(setup_data_quiz, uow):
    quiz = setup_data_quiz[0]
    _company = setup_data_quiz[1]
    user = setup_data_quiz[2]
    quiz_service = QuizService(uow)
    quiz = await quiz_service.get_quiz(str(quiz.id))
    question_id = str(quiz.questions[0].id)
    answer_id = str(quiz.questions[0].answers[0].id)
    assert question_id is not None
    await quiz_service.remove_answer(
        str(_company.id), str(quiz.id), user.id, question_id, answer_id
    )
    quiz = await quiz_service.get_quiz(str(quiz.id))
    assert len(quiz.questions[0].answers) == 2


@pytest.mark.asyncio
async def test_delete_quiz(setup_data_quiz, uow):
    quiz = setup_data_quiz[0]
    _company = setup_data_quiz[1]
    user = setup_data_quiz[2]
    quiz_service = QuizService(uow)
    await quiz_service.delete_quiz(str(_company.id), str(quiz.id), user.id)
    quizzes = await quiz_service.get_quizzes(str(_company.id), 1, 10)
    assert len(quizzes.items) == 0


@pytest.mark.asyncio
async def test_is_owner(setup_data_quiz, uow):
    quiz, company, user = setup_data_quiz
    quiz_service = QuizService(uow)
    assert await quiz_service.is_owner(user.id, company.id) == True


@pytest.mark.asyncio
async def test_is_admin(setup_data_invitation, uow):
    owner, company, member = setup_data_invitation[0:3]
    quiz_service = QuizService(uow)
    membership_service = MembershipService(uow)
    await membership_service.appoint_admin(str(member.id), str(company.id), owner.id)
    assert await quiz_service.is_admin(member.id, company.id) == True
