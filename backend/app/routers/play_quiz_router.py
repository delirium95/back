from fastapi import APIRouter, Depends
from redis.asyncio import Redis

from app.db.redis_client import RedisClient
from app.db.redis_client import get_redis_dependency
from app.dependencies import get_current_user, get_play_quiz_service, get_quiz_service
from app.models import User
from app.schemas.quiz_attempt_schema import ReceivedAnswers
from app.services import QuizService
from app.services.play_quiz_service import PlayQuizService
from app.utils import ExportUtil

router = APIRouter(prefix="/play-quiz", tags=["Play Quiz"])


@router.post("/{quiz_uuid}", description="Play quiz")
async def play_quiz(
    quiz_uuid: str,
    data: ReceivedAnswers,
    user: User = Depends(get_current_user),
    play_quiz_service=Depends(get_play_quiz_service),
    redis: RedisClient = Depends(get_redis_dependency),
):
    return await play_quiz_service.create_attempt(data, user.id, quiz_uuid, redis)


@router.post("/attempt/{quiz_attempt_uuid}", description="Continue quiz")
async def continue_quiz(
    quiz_attempt_uuid: str,
    data: ReceivedAnswers,
    user: User = Depends(get_current_user),
    play_quiz_service=Depends(get_play_quiz_service),
    redis: RedisClient = Depends(get_redis_dependency),
):
    return await play_quiz_service.continue_attempt(
        quiz_attempt_uuid, user.id, data, redis
    )


@router.get("/score/{company_uuid}", description="Get total score across company")
async def get_total_score_within_company(
    company_uuid: str,
    user: User = Depends(get_current_user),
    play_quiz_service: PlayQuizService = Depends(get_play_quiz_service),
):
    return await play_quiz_service.calculate_score_within_company(user.id, company_uuid)


@router.get("/score", description="Get total score across all companies")
async def get_total_average_score(
    user: User = Depends(get_current_user),
    play_quiz_service: PlayQuizService = Depends(get_play_quiz_service),
):
    return await play_quiz_service.calculate_score_within_system(user.id)


@router.get(
    "/attempt/{quiz_attempt_uuid}",
    description="Get quiz results for user",
)
async def get_quiz_results(
    quiz_attempt_uuid: str,
    user: User = Depends(get_current_user),
    play_quiz_service: PlayQuizService = Depends(get_play_quiz_service),
    redis: Redis = Depends(get_redis_dependency),
):
    return await play_quiz_service.get_quiz_results(quiz_attempt_uuid, user.id, redis)


@router.get(
    "/attempt/user/{user_uuid}/{company_uuid}",
    description="Get user results for admin/owner",
)
async def get_user_results(
    user_uuid: str,
    company_uuid: str,
    user: User = Depends(get_current_user),
    play_quiz_service: PlayQuizService = Depends(get_play_quiz_service),
    quiz_service: QuizService = Depends(get_quiz_service),
):
    return await play_quiz_service.get_user_quiz_results(
        user_uuid, company_uuid, user.id, quiz_service
    )


@router.get(
    "/attempt/company/{company_uuid}", description="Get results for company users"
)
async def get_company_results(
    company_uuid: str,
    user: User = Depends(get_current_user),
    play_quiz_service: PlayQuizService = Depends(get_play_quiz_service),
    quiz_service: QuizService = Depends(get_quiz_service),
):
    return await play_quiz_service.get_company_users_quiz_results(
        user.id, company_uuid, quiz_service
    )


@router.get("/export/{quiz_uuid}", description="Export quiz results for specific quiz")
async def export_quiz_results(
    quiz_uuid: str,
    user: User = Depends(get_current_user),
    play_quiz_service: PlayQuizService = Depends(get_play_quiz_service),
    quiz_service: QuizService = Depends(get_quiz_service),
):
    df = await play_quiz_service.get_export_results_for_quiz(
        quiz_uuid, user.id, quiz_service
    )
    return ExportUtil.dataframe_to_csv_response(df, filename=f"{quiz_uuid}.csv")


@router.get(
    "/results/user/",
    description="A list of average scores for each quiz taken by the user with time ranges.",
)
async def get_user_average_scores(
    user: User = Depends(get_current_user),
    play_quiz_service: PlayQuizService = Depends(get_play_quiz_service),
):
    return await play_quiz_service.get_each_quiz_results_by_week(user.id)


@router.get(
    "/results/completed",
    description="A list of quizzes along with the timestamps of their last completion.",
)
async def get_user_completed_results(
    user: User = Depends(get_current_user),
    play_quiz_service: PlayQuizService = Depends(get_play_quiz_service),
):
    return await play_quiz_service.get_completed_quizzes(user.id)


@router.get(
    "/results/{company_uuid}",
    description="The average scores of all company members, with dynamics over time",
)
async def get_company_average_scores(
    company_uuid: str,
    user: User = Depends(get_current_user),
    play_quiz_service: PlayQuizService = Depends(get_play_quiz_service),
    quiz_service: QuizService = Depends(get_quiz_service),
):
    return await play_quiz_service.get_average_weekly_scores_across_company(
        user.id, company_uuid, quiz_service
    )


@router.get(
    "/results/{company_uuid}/{user_uuid}",
    description="detailed average scores for each quiz taken by a selected user, with trends over time",
)
async def get_user_average_scores(
    company_uuid: str,
    user_uuid: str,
    user: User = Depends(get_current_user),
    play_quiz_service: PlayQuizService = Depends(get_play_quiz_service),
    quiz_service: QuizService = Depends(get_quiz_service),
):
    return await play_quiz_service.get_average_score_for_selected_user(
        user.id, company_uuid, user_uuid, quiz_service
    )
