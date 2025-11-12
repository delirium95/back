from datetime import datetime

import pytest

from app.models import QuizResult
from app.models.quiz_attempt import QuizAttempt
from app.services import PlayQuizService
from app.tests.test_uow import TestUnitOfWork


@pytest.mark.asyncio
async def test_play_quiz(setup_data_play_quiz):
    received_answers_data, user, quiz, company = setup_data_play_quiz
    async with TestUnitOfWork() as uow:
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
                attempt_finished=datetime.now(),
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

    assert attempt.score == 1
    assert await uow.attempts.get_total_average_score(user.id) == 1
    assert quiz.frequency == 1
    assert attempt.is_completed is True


@pytest.mark.asyncio
async def test_get_completed_quizzes(setup_data_play_quiz):
    received_answers_data, user, quiz, company = setup_data_play_quiz
    async with TestUnitOfWork() as uow:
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
                attempt_finished=datetime.now(),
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
        play_quiz_service = PlayQuizService(uow=uow)
        result = await play_quiz_service.get_completed_quizzes(user.id)
        assert len(result) == 1
        assert str(quiz.id) in result[0].get("quiz_id")
