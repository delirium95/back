import logging
import uuid

from app.models.answer import Answer
from app.models.notifications import Notification
from app.models.question import Question
from app.schemas import (
    QuestionCreate,
    QuestionUpdate,
    QuizPaginatedResponse,
    AnswerCreate,
    AnswerUpdate,
    AnswerResponse,
    QuizCreate,
    QuizUpdate,
)
from app.utils.enums.enums import UserRole, NotificationStatus
from app.utils.exceptions import (
    InvalidIdException,
    CompanyNotExistException,
    WrongOwnerException,
    QuestionAlreadyExists,
    WrongPermissionException,
    QuizDublicateException,
    QuizNotExistException,
    ModelDoesntExistException,
)
from app.utils.exceptions.exceptions import AnswerAlreadyExists


class QuizService:
    def __init__(self, uow):
        self.uow = uow

    async def create_quiz(self, data: QuizCreate, company_id: str, user_id: uuid.UUID):
        try:
            company_uuid = uuid.UUID(company_id)
        except ValueError:
            logging.error(f"Invalid id: {company_id}")
            raise InvalidIdException
        async with self.uow as uow:
            company = await uow.companies.get_by_id(company_uuid)
            if not company:
                raise CompanyNotExistException
            quiz = await uow.quizzes.get_by_field("title", data.title)
            if quiz:
                raise QuizDublicateException
            if await self.is_owner(user_id, company.id) or await self.is_admin(
                user_id, company.id
            ):
                ids = await uow.memberships.get_memberships_ids(company.id)
                objs = [
                    Notification(
                        status=NotificationStatus.UNREAD.value,
                        message="Be a part!",
                        user_id=_id,
                    )
                    for _id in ids
                ]
                notifications = await uow.notifications.create_many(objs)
                return await uow.quizzes.create_quiz(data)
            else:
                raise WrongPermissionException

    async def get_quiz(self, quiz_id: str):
        try:
            quiz_uuid = uuid.UUID(quiz_id)
        except ValueError:
            logging.error(f"Invalid id: {quiz_id}")
            raise InvalidIdException
        async with self.uow as uow:
            quiz = await uow.quizzes.get_quiz(quiz_uuid)
            if not quiz:
                raise QuizNotExistException
            return quiz

    async def get_quizzes(
        self, company_id: str, page_number: int = 1, page_size: int = 10
    ):
        try:
            company_uuid = uuid.UUID(company_id)
        except ValueError:
            logging.error(f"Invalid id: {company_id}")
            raise InvalidIdException
        async with self.uow as uow:
            quizzes = await uow.quizzes.get_quizzes(
                company_uuid, page_number, page_size
            )
            return QuizPaginatedResponse(items=quizzes)

    async def update_quiz(
        self, company_id: str, quiz_id: str, user_uuid: uuid.UUID, data: QuizUpdate
    ):
        try:
            quiz_uuid = uuid.UUID(quiz_id)
            company_uuid = uuid.UUID(company_id)
        except ValueError:
            logging.error(f"Invalid id: {quiz_id}")
            raise InvalidIdException
        async with self.uow as uow:
            quiz = await uow.quizzes.get_quiz(quiz_uuid)
            if not quiz:
                raise InvalidIdException
            company = await uow.companies.get_by_id(company_uuid)
            if not company:
                raise CompanyNotExistException
            if await self.is_owner(user_uuid, company.id) or await self.is_admin(
                user_uuid, company.id
            ):
                updated_quiz = await uow.quizzes.update_quiz(quiz, data)
                return updated_quiz
            else:
                raise WrongPermissionException

    async def add_question(
        self, company_id: str, quiz_id: str, user_uuid: uuid.UUID, data: QuestionCreate
    ):
        try:
            company_uuid = uuid.UUID(company_id)
            quiz_uuid = uuid.UUID(quiz_id)
        except ValueError:
            raise InvalidIdException
        async with self.uow as uow:
            quiz = await uow.quizzes.get_quiz(quiz_uuid)
            company = await uow.companies.get_by_id(company_uuid)
            if not company or not quiz:
                raise ModelDoesntExistException
            if await self.is_owner(user_uuid, company.id) or await self.is_admin(
                user_uuid, company.id
            ):
                for question in quiz.questions:
                    if question.title == data.title:
                        raise QuestionAlreadyExists
                question = await uow.questions.create(
                    Question(**data.model_dump(exclude={"answers"}), quiz_id=quiz.id)
                )
                answers = await uow.answers.create_many(
                    [
                        Answer(**answer.model_dump(), question_id=question.id)
                        for answer in data.answers
                    ]
                )
                return await self.uow.questions.get_question(question.id)
            else:
                raise WrongOwnerException

    async def add_answer(
        self,
        company_id: str,
        quiz_id: str,
        user_uuid: uuid.UUID,
        question_id: str,
        data: AnswerCreate,
    ):
        try:
            quiz_uuid = uuid.UUID(quiz_id)
            company_uuid = uuid.UUID(company_id)
            question_uuid = uuid.UUID(question_id)
        except ValueError:
            logging.error(f"Invalid id: {quiz_id}")
            raise InvalidIdException
        async with self.uow as uow:
            quiz = await uow.quizzes.get_quiz(quiz_uuid)
            if not quiz:
                raise InvalidIdException
            company = await uow.companies.get_by_id(company_uuid)
            if not company:
                raise CompanyNotExistException
            if not await self.is_owner(
                user_uuid, company.id
            ) and not await self.is_admin(user_uuid, company.id):
                raise WrongOwnerException
            question = await uow.questions.get_question(question_uuid)
            if not question:
                raise InvalidIdException
            if question.quiz_id != quiz_uuid:
                raise InvalidIdException
            for answer in question.answers:
                if answer.title == data.title:
                    raise AnswerAlreadyExists
            _answer = await uow.answers.add_answer(question, data)
            return AnswerResponse.model_validate(_answer)

    async def remove_question(
        self,
        company_id: str,
        quiz_id: str,
        user_uuid: uuid.UUID,
        question_id: str,
    ):
        try:
            quiz_uuid = uuid.UUID(quiz_id)
            company_uuid = uuid.UUID(company_id)
            question_uuid = uuid.UUID(question_id)
        except ValueError:
            logging.error(f"Invalid id: {quiz_id}")
            raise InvalidIdException
        async with self.uow as uow:
            quiz = await uow.quizzes.get_quiz(quiz_uuid)
            if not quiz:
                raise InvalidIdException
            company = await uow.companies.get_by_id(company_uuid)
            if not company:
                raise CompanyNotExistException
            if not await self.is_owner(
                user_uuid, company.id
            ) and not await self.is_admin(user_uuid, company.id):
                raise WrongOwnerException
            question = await uow.questions.get_by_id(question_uuid)
            if not question:
                raise InvalidIdException
            if question.quiz_id != quiz_uuid:
                raise InvalidIdException
            return await uow.questions.delete(question.id)

    async def edit_question(
        self,
        company_id: str,
        quiz_id: str,
        user_uuid: uuid.UUID,
        question_id: str,
        data: QuestionUpdate,
    ):
        try:
            quiz_uuid = uuid.UUID(quiz_id)
            company_uuid = uuid.UUID(company_id)
            question_uuid = uuid.UUID(question_id)
        except ValueError:
            logging.error(f"Invalid id: {quiz_id}")
            raise InvalidIdException
        async with self.uow as uow:
            quiz = await uow.quizzes.get_quiz(quiz_uuid)
            if not quiz:
                raise InvalidIdException
            company = await uow.companies.get_by_id(company_uuid)
            if not company:
                raise CompanyNotExistException
            if not await self.is_owner(
                user_uuid, company.id
            ) and not await self.is_admin(user_uuid, company.id):
                raise WrongOwnerException
            question = await uow.questions.get_question(question_uuid)
            if not question:
                raise InvalidIdException
            if question.quiz_id != quiz_uuid:
                raise InvalidIdException
            return await uow.questions.update(
                question.id, data.model_dump(exclude_unset=True)
            )

    async def edit_answer(
        self,
        company_id: str,
        quiz_id: str,
        user_uuid: uuid.UUID,
        question_id: str,
        answer_id: str,
        data: AnswerUpdate,
    ):
        try:
            quiz_uuid = uuid.UUID(quiz_id)
            company_uuid = uuid.UUID(company_id)
            question_uuid = uuid.UUID(question_id)
            answer_uuid = uuid.UUID(answer_id)
        except ValueError:
            logging.error(f"Invalid id: {quiz_id}")
            raise InvalidIdException
        async with self.uow as uow:
            quiz = await uow.quizzes.get_quiz(quiz_uuid)
            if not quiz:
                raise InvalidIdException
            company = await uow.companies.get_by_id(company_uuid)
            if not company:
                raise CompanyNotExistException
            if not await self.is_owner(
                user_uuid, company.id
            ) and not await self.is_admin(user_uuid, company.id):
                raise WrongOwnerException
            question = await uow.questions.get_by_id(question_uuid)
            if not question:
                raise InvalidIdException
            if question.quiz_id != quiz_uuid:
                raise InvalidIdException
            answer = await uow.answers.get_by_id(answer_uuid)
            if not answer:
                raise InvalidIdException
            if answer.question_id != question_uuid:
                raise InvalidIdException
            return await uow.answers.update(
                answer.id, data.model_dump(exclude_unset=True)
            )

    async def remove_answer(
        self,
        company_id: str,
        quiz_id: str,
        user_uuid: uuid.UUID,
        question_id: str,
        answer_id: str,
    ):
        try:
            quiz_uuid = uuid.UUID(quiz_id)
            company_uuid = uuid.UUID(company_id)
            question_uuid = uuid.UUID(question_id)
            answer_uuid = uuid.UUID(answer_id)
        except ValueError:
            logging.error(f"Invalid id: {quiz_id}")
            raise InvalidIdException
        async with self.uow as uow:
            quiz = await uow.quizzes.get_quiz(quiz_uuid)
            if not quiz:
                raise InvalidIdException
            company = await uow.companies.get_by_id(company_uuid)
            if not company:
                raise CompanyNotExistException
            if not await self.is_owner(
                user_uuid, company.id
            ) and not await self.is_admin(user_uuid, company.id):
                raise WrongOwnerException
            question = await uow.questions.get_by_id(question_uuid)
            if not question:
                raise InvalidIdException
            if question.quiz_id != quiz_uuid:
                raise InvalidIdException
            answer = await uow.answers.get_by_id(answer_uuid)
            if not answer:
                raise InvalidIdException
            if answer.question_id != question_uuid:
                raise InvalidIdException
            return await uow.answers.delete(answer.id)

    async def delete_quiz(self, company_id: str, quiz_id: str, user_uuid: uuid.UUID):
        try:
            quiz_uuid = uuid.UUID(quiz_id)
            company_uuid = uuid.UUID(company_id)
        except ValueError:
            logging.error(f"Invalid id: {quiz_id}")
            raise InvalidIdException
        async with self.uow as uow:
            quiz = await uow.quizzes.get_quiz(quiz_uuid)
            if not quiz:
                raise InvalidIdException
            company = await uow.companies.get_by_id(company_uuid)
            if not company:
                raise CompanyNotExistException
            if not await self.is_owner(
                user_uuid, company.id
            ) and not await self.is_admin(user_uuid, company.id):
                raise WrongOwnerException
            return await uow.quizzes.delete(quiz_uuid)

    async def is_admin(self, user_uuid: uuid.UUID, company_uuid: uuid.UUID):
        async with self.uow as uow:
            membership = await uow.memberships.get_membership(user_uuid, company_uuid)
            if membership is None:
                return False
            if membership.role == UserRole.ADMIN.value:
                return True
        return False

    async def is_owner(self, user_uuid: uuid.UUID, company_uuid: uuid.UUID):
        async with self.uow as uow:
            company = await uow.companies.get_company(company_uuid)
            if not company:
                raise CompanyNotExistException
            if company.owner_id == user_uuid:
                return True
        return False
