from fastapi import APIRouter, Depends

from app.dependencies import (
    get_current_user,
    get_quiz_service,
)
from app.models import User
from app.schemas import AnswerCreate, AnswerUpdate, QuizResponse, QuizCreate
from app.schemas import (
    QuizPaginatedResponse,
    QuizUpdate,
    QuestionCreate,
    QuestionResponse,
    QuestionUpdate,
)
from app.services import QuizService

router = APIRouter(
    prefix="/quiz",
    tags=["Quiz"],
)


@router.post(
    "/{company_uuid}",
    response_model=QuizResponse,
    description="Create quiz",
    status_code=201,
)
async def create_quiz(
    company_uuid: str,
    data: QuizCreate,
    user: User = Depends(get_current_user),
    quiz_service: QuizService = Depends(get_quiz_service),
):
    return await quiz_service.create_quiz(data, company_uuid, user.id)


@router.get(
    "/{quiz_uuid}",
    response_model=QuizResponse,
    description="Get quiz",
    status_code=200,
)
async def get_quiz(
    quiz_uuid: str,
    quiz_service: QuizService = Depends(get_quiz_service),
):
    return await quiz_service.get_quiz(quiz_uuid)


@router.get(
    "/{company_uuid}/{page_number}/{page_size}",
    response_model=QuizPaginatedResponse,
    description="Get company quizzes",
    status_code=200,
)
async def get_company_quizzes(
    company_uuid: str,
    page_number: int = 1,
    page_size: int = 10,
    quiz_service: QuizService = Depends(get_quiz_service),
):
    return await quiz_service.get_quizzes(company_uuid, page_number, page_size)


@router.patch(
    "/{company_uuid}/{quiz_uuid}",
    response_model=QuizResponse,
    description="Update quiz",
    status_code=200,
)
async def update_quiz(
    company_uuid: str,
    quiz_uuid: str,
    data: QuizUpdate,
    user: User = Depends(get_current_user),
    quiz_service: QuizService = Depends(get_quiz_service),
):
    return await quiz_service.update_quiz(company_uuid, quiz_uuid, user.id, data)


@router.post(
    "/{company_uuid}/{quiz_uuid}/question",
    response_model=QuestionResponse,
    description="Add question to quiz",
    status_code=201,
)
async def add_question_to_quiz(
    company_uuid: str,
    quiz_uuid: str,
    data: QuestionCreate,
    user: User = Depends(get_current_user),
    quiz_service: QuizService = Depends(get_quiz_service),
):
    return await quiz_service.add_question(company_uuid, quiz_uuid, user.id, data)


@router.post(
    "/{company_uuid}/{quiz_uuid}/question/{question_uuid}/answer",
)
async def add_answer_to_question(
    company_uuid: str,
    quiz_uuid: str,
    question_uuid: str,
    data: AnswerCreate,
    user: User = Depends(get_current_user),
    quiz_service: QuizService = Depends(get_quiz_service),
):
    return await quiz_service.add_answer(
        company_uuid, quiz_uuid, user.id, question_uuid, data
    )


@router.patch(
    "/{company_uuid}/{quiz_uuid}/question/{question_uuid}",
    description="Update question",
    status_code=200,
)
async def update_question(
    company_uuid: str,
    quiz_uuid: str,
    question_uuid: str,
    data: QuestionUpdate,
    user: User = Depends(get_current_user),
    quiz_service: QuizService = Depends(get_quiz_service),
):
    return await quiz_service.edit_question(
        company_uuid, quiz_uuid, user.id, question_uuid, data
    )


@router.patch(
    "/{company_uuid}/{quiz_uuid}/question/{question_uuid}/answer/{answer_uuid}",
    description="Update answer",
    status_code=200,
)
async def update_answer(
    company_uuid: str,
    quiz_uuid: str,
    question_uuid: str,
    answer_uuid: str,
    data: AnswerUpdate,
    user: User = Depends(get_current_user),
    quiz_service: QuizService = Depends(get_quiz_service),
):
    return await quiz_service.edit_answer(
        company_uuid, quiz_uuid, user.id, question_uuid, answer_uuid, data
    )


@router.delete(
    "/{company_uuid}/{quiz_uuid}/question/{question_uuid}",
    description="Delete question from quiz",
    status_code=200,
)
async def delete_question_from_quiz(
    company_uuid: str,
    quiz_uuid: str,
    question_uuid: str,
    user: User = Depends(get_current_user),
    quiz_service: QuizService = Depends(get_quiz_service),
):
    return await quiz_service.remove_question(
        company_uuid, quiz_uuid, user.id, question_uuid
    )


@router.delete(
    "/{company_uuid}/{quiz_uuid}/question/{question_uuid}/answer/{answer_uuid}",
    description="Delete answer from question",
    status_code=200,
)
async def delete_answer_from_question(
    company_uuid: str,
    quiz_uuid: str,
    question_uuid: str,
    answer_uuid: str,
    user: User = Depends(get_current_user),
    quiz_service: QuizService = Depends(get_quiz_service),
):
    return await quiz_service.remove_answer(
        company_uuid, quiz_uuid, user.id, question_uuid, answer_uuid
    )


@router.delete(
    "/{company_uuid}/{quiz_uuid}",
    description="Delete quiz",
    status_code=200,
)
async def delete_quiz(
    company_uuid: str,
    quiz_uuid: str,
    user: User = Depends(get_current_user),
    quiz_service: QuizService = Depends(get_quiz_service),
):
    return await quiz_service.delete_quiz(company_uuid, quiz_uuid, user.id)
