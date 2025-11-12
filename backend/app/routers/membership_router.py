from fastapi import APIRouter, Depends
from fastapi.security import HTTPBearer

from app.dependencies import (
    get_current_user,
    get_invitation_service,
    get_company_service,
    get_membership_service,
)
from app.models import User
from app.schemas import (
    InvitationsListResponse,
    InvitationCreate,
    InvitationUpdate,
    InvitationResponse,
)
from app.services import InvitationService, CompanyService, MembershipService

router = APIRouter(
    prefix="/membership",
    tags=["Invitations"],
)

http_bearer = HTTPBearer()


@router.post(
    "/appoint/{user_uuid}/{company_uuid}",
    description="Appoint user to company",
    status_code=200,
)
async def appoint_admin_to_company(
    user_uuid: str,
    company_uuid: str,
    user: User = Depends(get_current_user),
    membership_service: MembershipService = Depends(get_membership_service),
):
    return await membership_service.appoint_admin(user_uuid, company_uuid, user.id)


@router.get(
    "/{company_uuid}/admins",
    description="Get admins",
    status_code=200,
)
async def get_admins(
    company_uuid: str,
    user: User = Depends(get_current_user),
    membership_service: MembershipService = Depends(get_membership_service),
):
    return await membership_service.get_admins(user.id, company_uuid)


@router.get(
    "/invitations",
    description="Get user invitations",
    response_model=InvitationsListResponse,
    status_code=200,
)
async def get_invitations(
    user: User = Depends(get_current_user),
    invitation_service: InvitationService = Depends(get_invitation_service),
):
    return await invitation_service.get_user_invitations(user.id)


@router.get(
    "/invitations/users",
    description="Get sent invitations",
    response_model=InvitationsListResponse,
    status_code=200,
)
async def get_sent_invitations(
    user: User = Depends(get_current_user),
    invitation_service: InvitationService = Depends(get_invitation_service),
):
    return await invitation_service.get_sent_invitations(user.id)


@router.get(
    "/{company_uuid}/{page_number}/{page_size}",
    description="Get all memberships",
    status_code=200,
)
async def get_memberships(
    company_uuid: str,
    page_number: int = 1,
    page_size: int = 10,
    user: User = Depends(get_current_user),
    company_service: CompanyService = Depends(get_company_service),
    membership_service: MembershipService = Depends(get_membership_service),
):
    return await membership_service.get_memberships(
        company_uuid, user.id, company_service, page_number, page_size
    )


@router.get(
    "/requests/",
    description="Get user membership requests",
    status_code=200,
)
async def get_requests(
    user: User = Depends(get_current_user),
    invitation_service: InvitationService = Depends(get_invitation_service),
):
    return await invitation_service.get_user_requests(user.id)


@router.get(
    "/requests/{company_uuid}",
    description="Get company membership pending requests",
    status_code=200,
)
async def get_requests(
    company_uuid: str,
    user: User = Depends(get_current_user),
    invitation_service: InvitationService = Depends(get_invitation_service),
    company_service: CompanyService = Depends(get_company_service),
):
    return await invitation_service.get_pending_requests(
        user.id, company_uuid, company_service
    )


@router.post(
    "/invitation",
    description="Create invitation",
    response_model=InvitationResponse,
    status_code=201,
)
async def create_invitation(
    data: InvitationCreate,
    user: User = Depends(get_current_user),
    invitation_service: InvitationService = Depends(get_invitation_service),
):
    return await invitation_service.create_invitation(data, user.id)


@router.post(
    "/request",
    description="Create request",
    response_model=InvitationResponse,
    status_code=201,
)
async def create_request(
    data: InvitationCreate,
    user=Depends(get_current_user),
    invitation_service: InvitationService = Depends(get_invitation_service),
):
    return await invitation_service.create_request(data, user.id)


@router.patch(
    "/{invitation_id}",
    description="Update invitation",
    response_model=InvitationResponse,
    status_code=200,
)
async def update_invitation(
    invitation_id: str,
    data: InvitationUpdate,
    user: User = Depends(get_current_user),
    invitation_service: InvitationService = Depends(get_invitation_service),
):
    return await invitation_service.update_invitation(invitation_id, data, user.id)


@router.delete(
    "/{invitation_id}",
    description="Cancel invitation",
    status_code=200,
)
async def cancel_invitation(
    invitation_id: str,
    user: User = Depends(get_current_user),
    invitation_service: InvitationService = Depends(get_invitation_service),
):
    return await invitation_service.cancel_invitation(invitation_id, user.id)


@router.post(
    "/accept/{invitation_id}",
    description="Accept invitation",
    status_code=200,
)
async def accept_invitation(
    invitation_id: str,
    user: User = Depends(get_current_user),
    invitation_service: InvitationService = Depends(get_invitation_service),
    company_service: CompanyService = Depends(get_company_service),
):
    return await invitation_service.accept_invitation(
        invitation_id, user.id, company_service
    )


@router.post(
    "/request/accept/{invitation_id}",
    description="Accept request",
    status_code=200,
)
async def accept_request(
    invitation_id: str,
    user: User = Depends(get_current_user),
    invitation_service: InvitationService = Depends(get_invitation_service),
):
    return await invitation_service.accept_request(invitation_id, user.id)


@router.post(
    "/decline/{invitation_id}",
    description="Decline invitation",
    status_code=200,
)
async def decline_invitation(
    invitation_id: str,
    user: User = Depends(get_current_user),
    invitation_service: InvitationService = Depends(get_invitation_service),
):
    return await invitation_service.decline_invitation(invitation_id, user.id)


@router.delete(
    "/delete/{user_uuid}/{company_uuid}/",
    description="Remove user from company",
    status_code=200,
)
async def remove_user_from_company(
    user_uuid: str,
    company_uuid: str,
    user: User = Depends(get_current_user),
    membership_service: MembershipService = Depends(get_membership_service),
):
    return await membership_service.remove_user_from_company(
        company_uuid, user_uuid, user.id
    )


@router.delete(
    "/leave/{company_uuid}",
    description="Leave company",
    status_code=200,
)
async def remove_invitation(
    company_uuid: str,
    user: User = Depends(get_current_user),
    membership_service: MembershipService = Depends(get_membership_service),
):
    return await membership_service.leave_company(company_uuid, user.id)
