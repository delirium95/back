from fastapi import APIRouter, UploadFile, File, Depends

from app.dependencies import (
    get_import_service,
    get_quiz_service,
    get_current_user,
    get_company_service,
)
from app.models import User
from app.services import ImportService, QuizService, CompanyService

router = APIRouter(
    prefix="/import",
    tags=["Import"],
)


@router.post(
    "/",
    description="Import data",
    status_code=201,
)
async def import_data(
    file: UploadFile = File(...),
    user: User = Depends(get_current_user),
    import_service: ImportService = Depends(get_import_service),
    quiz_service: QuizService = Depends(get_quiz_service),
    company_service: CompanyService = Depends(get_company_service),
):
    return await import_service.process_file(
        file, quiz_service, user.id, company_service
    )
