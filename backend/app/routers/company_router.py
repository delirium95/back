from fastapi import APIRouter, Query
from fastapi.params import Depends
from fastapi.security import HTTPBearer
from starlette import status

from app.dependencies import (
    get_company_service,
    get_current_user,
)
from app.models import User
from app.schemas.company_schema import (
    CompanyList,
    CompanyBase,
    CompanyUpdate,
    CompanyDetailResponse,
)
from app.services.company_service import CompanyService

router = APIRouter(
    prefix="/company",
    tags=["Company"],
)
http_bearer = HTTPBearer()


@router.get(
    "/",
    description="Get company list",
    response_model=CompanyList,
    status_code=status.HTTP_200_OK,
)
async def get_company_list(
    page_number: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    company_service: CompanyService = Depends(get_company_service),
):
    return await company_service.get_companies_list(page_number, page_size)


# JWT API
@router.get(
    "/{company_uuid}",
    description="Get company detail",
    response_model=CompanyDetailResponse,
    status_code=status.HTTP_200_OK,
)
async def get_company(
    company_uuid: str,
    company_service: CompanyService = Depends(get_company_service),
    user: User = Depends(get_current_user),
):
    return await company_service.get_company(company_uuid, user.id)


@router.post(
    "/",
    description="Create company",
    response_model=CompanyDetailResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_company(
    company: CompanyBase,
    company_service: CompanyService = Depends(get_company_service),
    user: User = Depends(get_current_user),
):
    return await company_service.create_company(company, user.id)


@router.patch(
    "/{company_uuid}",
    description="Update company by id",
    response_model=CompanyDetailResponse,
    status_code=status.HTTP_200_OK,
)
async def update_company(
    company_uuid: str,
    data: CompanyUpdate,
    company_service: CompanyService = Depends(get_company_service),
    user: User = Depends(get_current_user),
):
    return await company_service.update_company(company_uuid, data, user.id)


@router.patch(
    "/{company_uuid}/visibility",
    description="Update company visibility",
    response_model=CompanyDetailResponse,
    status_code=status.HTTP_200_OK,
)
async def update_company_visibility(
    company_uuid: str,
    company_service: CompanyService = Depends(get_company_service),
    user: User = Depends(get_current_user),
):
    return await company_service.change_visibility(company_uuid, user.id)


@router.delete(
    "/{company_uuid}",
    description="Delete company",
    status_code=status.HTTP_200_OK,
)
async def delete_company(
    company_uuid: str,
    company_service: CompanyService = Depends(get_company_service),
    user: User = Depends(get_current_user),
):
    return await company_service.delete_company(company_uuid, user.id)
