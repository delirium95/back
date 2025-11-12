import json
import uuid

import pandas as pd
from fastapi import UploadFile

from app.schemas import (
    AnswerCreate,
    QuestionCreate,
    QuizCreate,
    QuizUpdate,
    AnswerUpdate,
    QuestionUpdate,
    QuizResponse,
)
from app.utils.exceptions import ModelDoesntExistException


class ImportService:
    def __init__(self, uow):
        self.uow = uow

    async def process_file(
        self, file: UploadFile, quiz_service, user_id: uuid.UUID, company_service
    ):
        df = pd.read_excel(file.file)
        created_quizzes = []

        for _, row in df.iterrows():
            quiz_id = row.get("quiz_id")
            title = row.get("quiz_title", "")
            description = row.get("quiz_description", "")
            company_id = str(row.get("company_id"))
            questions_data = json.loads(row.get("questions", "{}"))

            company = await company_service.get_company(company_id, user_id)
            if pd.isna(quiz_id) or quiz_id is None:
                questions = []

                for q in questions_data:
                    answers = [
                        AnswerCreate(title=a["title"], is_correct=bool(a["is_correct"]))
                        for a in q["answers"]
                    ]
                    question = QuestionCreate(title=q["title"], answers=answers)
                    questions.append(question)
                    quiz_data = QuizCreate(
                        title=title,
                        description=description,
                        company_id=uuid.UUID(company_id),
                        questions=questions,
                    )
                quiz = await quiz_service.create_quiz(quiz_data, company_id, user_id)
                created_quizzes.append(QuizResponse.model_validate(quiz))
            else:
                quiz = await quiz_service.get_quiz(quiz_id)
                if not quiz:
                    raise ModelDoesntExistException

                quiz_update = QuizUpdate(title=title, description=description)
                await quiz_service.update_quiz(
                    company_id, quiz_id, user_id, quiz_update
                )

                for q in questions_data:
                    question_id = q.get("question_id")
                    if question_id:
                        question_update = QuestionUpdate(title=q["title"])
                        await quiz_service.edit_question(
                            company_id, quiz_id, user_id, question_id, question_update
                        )
                        for a in q["answers"]:
                            if a.get("answer_id"):
                                answer_update = AnswerUpdate(
                                    id=a["answer_id"],
                                    title=a["title"],
                                    is_correct=bool(a["is_correct"]),
                                    question_id=question_id,
                                )
                                await quiz_service.edit_answer(
                                    company_id,
                                    quiz_id,
                                    user_id,
                                    question_id,
                                    a["answer_id"],
                                    answer_update,
                                )
                            else:
                                answer_create = AnswerCreate(
                                    title=a["title"], is_correct=bool(a["is_correct"])
                                )
                                await quiz_service.add_answer(
                                    company_id,
                                    quiz_id,
                                    user_id,
                                    question_id,
                                    answer_create,
                                )
                    else:
                        answers = [
                            AnswerCreate(
                                title=a["title"], is_correct=bool(a["is_correct"])
                            )
                            for a in q["answers"]
                        ]
                        new_question = QuestionCreate(title=q["title"], answers=answers)
                        question_id = await quiz_service.add_question(
                            company_id, quiz_id, user_id, new_question
                        )

                updated_quiz = await quiz_service.get_quiz(quiz_id)
                created_quizzes.append(QuizResponse.model_validate(updated_quiz))

        return created_quizzes
