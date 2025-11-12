import logging
import pickle
import uuid
from datetime import datetime
from typing import Optional

import pandas as pd
from fastapi.encoders import jsonable_encoder
from redis.asyncio import Redis

from app.db import UnitOfWork
from app.models import Quiz
from app.models.quiz_attempt import QuizAttempt
from app.models.quiz_results import QuizResult
from app.schemas.quiz_attempt_schema import ReceivedAnswers
from app.utils.exceptions import (
    QuizNotExistException,
    InvalidIdException,
    ModelDoesntExistException,
    AttemptDoesntBelongToUserException,
    WrongPermissionException,
    WrongMembershipException,
)


class PlayQuizService:
    def __init__(self, uow: UnitOfWork):
        self.uow = uow

    async def create_attempt(
        self,
        data: ReceivedAnswers,
        user_uuid: uuid.UUID,
        quiz_uuid: uuid.UUID,
        redis: Optional[Redis] = None,
    ):
        score = 0
        async with self.uow as uow:
            quiz: Quiz = await uow.quizzes.get_quiz(quiz_uuid)
            if not quiz:
                raise QuizNotExistException
            if not await self.is_member(user_uuid, quiz.company_id):
                raise WrongMembershipException
            question_ids = [q.question_id for q in data.answers]
            questions = await uow.questions.get_by_ids(question_ids)
            q_map = {str(q.id): q for q in questions}

            for user_answer in data.answers:
                q = q_map.get(str(user_answer.question_id))
                if not q:
                    continue
                correct_answer_ids = {str(a.id) for a in q.answers if a.is_correct}
                user_answer_ids = {str(a_id) for a_id in user_answer.answer_id}
                if user_answer_ids == correct_answer_ids:
                    score += 1

            quiz.frequency += 1
            answered_q_ids = {a.question_id for a in data.answers}
            is_completed = answered_q_ids == {q.id for q in quiz.questions}
            attempt = await uow.attempts.create(
                QuizAttempt(
                    score=score,
                    quiz_id=quiz.id,
                    user_id=user_uuid,
                    is_completed=is_completed,
                )
            )
            if is_completed:
                attempt.attempt_finished = datetime.now()
            quiz_result = await uow.results.create(
                QuizResult(
                    user_answers=[
                        {
                            "question_id": str(ans.question_id),
                            "answer_id": [str(a) for a in ans.answer_id],
                        }
                        for ans in data.answers
                    ],
                    score=score,
                    user_id=user_uuid,
                    quiz_attempt_id=attempt.id,
                )
            )
            logging.info(
                f"Created new attempt:{attempt.id} for quiz:{quiz.id} for user:{user_uuid}"
            )
            combined_data = {"attempt": attempt}
            redis_data = pickle.dumps(combined_data)
            if redis is not None:
                await redis.set(
                    f"Attempt:{user_uuid}:{attempt.id}", redis_data, ex=172800
                )
            return attempt

    async def continue_attempt(
        self,
        quiz_attempt_id: str,
        user_uuid: uuid.UUID,
        data: ReceivedAnswers,
        redis: Optional[Redis] = None,
    ):
        try:
            quiz_attempt_uuid = uuid.UUID(quiz_attempt_id)
        except ValueError:
            raise InvalidIdException
        async with self.uow as uow:
            quiz_attempt: QuizAttempt = await uow.attempts.get_quiz_attempt(
                quiz_attempt_uuid
            )
            if not quiz_attempt:
                raise ModelDoesntExistException
            quiz_result: QuizResult = quiz_attempt.quiz_results
            if quiz_attempt.user_id != user_uuid:
                raise AttemptDoesntBelongToUserException
            quiz_id = quiz_attempt.quiz_id
            quiz = await uow.quizzes.get_quiz(quiz_id)
            if not quiz:
                raise ModelDoesntExistException
            if not await self.is_member(user_uuid, quiz.company_id):
                raise WrongMembershipException
            questions = await uow.questions.get_by_ids([q.id for q in quiz.questions])
            questions_map = {str(q.id): q for q in questions}

            all_answers = (
                quiz_result.user_answers.copy() if quiz_result.user_answers else []
            )

            for new_answer in data.answers:
                q_id_str = str(new_answer.question_id)
                if q_id_str in questions_map:
                    all_answers = [
                        ans
                        for ans in all_answers
                        if str(ans["question_id"]) != q_id_str
                    ]
                    all_answers.append(new_answer.model_dump())

            score = 0
            for ans in all_answers:
                q = questions_map[str(ans["question_id"])]
                correct_answer_ids = {str(a.id) for a in q.answers if a.is_correct}
                given_answer_ids = {str(aid) for aid in ans["answer_id"]}
                if correct_answer_ids == given_answer_ids:
                    score += 1

            quiz_attempt.score = score
            quiz_attempt.is_completed = len(all_answers) == len(questions)
            if quiz_attempt.is_completed:
                quiz_attempt.attempt_finished = datetime.now()
            quiz_attempt.attempt_continued = datetime.now()
            quiz_result.score = score

            combined_data = {"attempt": quiz_attempt, "result": quiz_result}
            redis_data = pickle.dumps(combined_data)
            if redis is not None:
                await redis.set(
                    f"Attempt:{user_uuid}:{quiz_attempt.id}", redis_data, ex=172800
                )
            return quiz_attempt

    async def calculate_score_within_company(
        self, user_uuid: uuid.UUID, company_uuid: str
    ):
        try:
            company_uuid = uuid.UUID(company_uuid)
        except ValueError:
            logging.error(f"Invalid id: {company_uuid}")
            raise InvalidIdException
        async with self.uow as uow:
            return await uow.attempts.get_score_within_a_company(
                user_uuid, company_uuid
            )

    async def calculate_score_within_system(self, user_uuid: uuid.UUID):
        async with self.uow as uow:
            return await uow.attempts.get_total_average_score(user_uuid)

    async def get_quiz_results(
        self, quiz_attempt_id: str, user_uuid: uuid.UUID, redis: Optional[Redis]
    ):
        try:
            quiz_attempt_uuid = uuid.UUID(quiz_attempt_id)
        except ValueError:
            raise InvalidIdException
        redis_obj = await redis.get(f"Attempt:{user_uuid}:{quiz_attempt_id}")
        quiz_attempt = pickle.loads(redis_obj)
        if not quiz_attempt:
            async with self.uow as uow:
                quiz_attempt: QuizAttempt = await uow.attempts.get_quiz_attempt(
                    quiz_attempt_uuid
                )
                if user_uuid != quiz_attempt.user_id:
                    raise WrongPermissionException
                if not quiz_attempt:
                    raise ModelDoesntExistException
                if not await self.is_member(user_uuid, quiz_attempt.quiz.company_id):
                    raise WrongMembershipException
        return quiz_attempt

    async def get_user_quiz_results(
        self,
        quiz_participant_id: str,
        company_uuid: str,
        user_id: uuid.UUID,
        quiz_service,
    ):
        try:
            quiz_participant_uuid = uuid.UUID(quiz_participant_id)
            company_uuid = uuid.UUID(company_uuid)
        except ValueError:
            raise InvalidIdException
        if not await quiz_service.is_admin(
            user_id, company_uuid
        ) and not await quiz_service.is_owner(user_id, company_uuid):
            raise WrongPermissionException
        async with self.uow as uow:
            results = await uow.attempts.get_user_quiz_attempts(
                quiz_participant_uuid, company_uuid
            )
            if not results:
                return ModelDoesntExistException
            return results

    async def get_company_users_quiz_results(
        self, user_id: uuid.UUID, company_uuid: str, quiz_service
    ):
        try:
            company_uuid = uuid.UUID(company_uuid)
        except ValueError:
            raise InvalidIdException
        if not await quiz_service.is_owner(
            user_id, company_uuid
        ) and not await quiz_service.is_admin(user_id, company_uuid):
            raise WrongPermissionException
        async with self.uow as uow:
            results = await uow.attempts.get_company_users_quiz_attempts(company_uuid)
            if not results:
                return ModelDoesntExistException
            return results

    async def get_export_results_for_quiz(
        self, quiz_id: str, user_uuid: uuid.UUID, quiz_service
    ):
        try:
            quiz_uuid = uuid.UUID(quiz_id)
        except ValueError:
            raise InvalidIdException
        async with self.uow as uow:
            quiz: Quiz = await uow.quizzes.get_quiz(quiz_uuid)
            if not quiz:
                raise ModelDoesntExistException
            if not await quiz_service.is_admin(
                user_uuid, quiz.company_id
            ) and not await quiz_service.is_owner(user_uuid, quiz.company_id):
                raise WrongPermissionException
            results: list[QuizAttempt] = await uow.attempts.get_results_for_quiz(
                quiz_uuid
            )
            rows = []
            for obj in results:
                rows.append(jsonable_encoder(obj))
            df = pd.DataFrame(rows)
            return df

    async def is_member(self, user_uuid: uuid.UUID, company_id: uuid.UUID):
        async with self.uow as uow:
            membership = await uow.memberships.get_membership(user_uuid, company_id)
            if not membership:
                return False
        return True

    async def get_each_quiz_results_by_week(self, user_id: uuid.UUID):
        async with self.uow as uow:
            rows = await uow.attempts.get_weekly_quiz_attempts_by_user(user_id)

        resp = []
        for quiz_id, avg_score, week_start in rows:
            resp.append(
                {
                    "quiz_id": str(quiz_id),
                    "avg_score": round(float(avg_score), 2),
                    "week_start": week_start.isoformat(),
                }
            )
        return resp

    async def get_completed_quizzes(self, user_id: uuid.UUID):
        async with self.uow as uow:
            results = await uow.attempts.get_finished_attempts(user_id)
        resp = [
            {
                "quiz_id": str(quiz_id),
                "last_completed_at": last_completed_at.date().isoformat(),
            }
            for quiz_id, last_completed_at in results
        ]
        return resp

    async def get_average_weekly_scores_across_company(
        self, user_uuid: uuid.UUID, company_id: str, quiz_service
    ):
        try:
            company_uuid = uuid.UUID(company_id)
        except ValueError:
            raise InvalidIdException
        if not await quiz_service.is_owner(
            user_uuid, company_uuid
        ) and not await quiz_service.is_admin(user_uuid, company_uuid):
            raise WrongPermissionException
        async with self.uow as uow:
            ids = await uow.memberships.get_memberships_ids(company_uuid)
            results = await uow.attempts.get_company_users_weekly_scores(ids)
        resp = [
            {
                "user_id": str(user_id),
                "quiz_id": str(quiz_id),
                "week_start": week_start.date().isoformat(),
                "avg_score": round(float(avg_score), 2),
            }
            for user_id, quiz_id, week_start, avg_score in results
        ]
        return resp

    async def get_average_score_for_selected_user(
        self, user_uuid: uuid.UUID, company_id: str, selected_user_id: str, quiz_service
    ):
        try:
            company_uuid = uuid.UUID(company_id)
            selected_user_id = uuid.UUID(selected_user_id)
        except ValueError:
            raise InvalidIdException
        if not await quiz_service.is_owner(
            user_uuid, company_uuid
        ) and not await quiz_service.is_admin(user_uuid, company_uuid):
            raise WrongPermissionException
        async with self.uow as uow:
            results = await uow.attempts.get_average_score_and_quiz(selected_user_id)

        response = []
        for quiz_id, week_start, avg_score in results:
            response.append(
                {
                    "quiz_id": str(quiz_id),
                    "week_start": week_start.date().isoformat(),
                    "avg_score": round(float(avg_score), 2),
                }
            )
        return response

    async def get_users_and_timestamps(
        self, company_id: str, user_id: uuid.UUID, quiz_service
    ):
        try:
            company_uuid = uuid.UUID(company_id)
        except ValueError:
            raise InvalidIdException
        if not await quiz_service.is_owner(
            user_id, company_uuid
        ) and not await quiz_service.is_admin(user_id, company_uuid):
            raise WrongPermissionException
        async with self.uow as uow:
            results = await uow.attempts.get_users_and_timestamps(user_id)
        return results
