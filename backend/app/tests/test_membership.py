import pytest

from app.services import (
    MembershipService,
    PlayQuizService,
)
from app.utils.enums import MembershipRequest, MembershipStatus, UserRole


@pytest.mark.asyncio
async def test_create_invitation(setup_data_invitation):
    invitation = setup_data_invitation[3]
    assert invitation.status == MembershipStatus.PENDING.value


@pytest.mark.asyncio
async def test_accept_invitation_and_check_membership(setup_data_invitation):
    member = setup_data_invitation[2]
    invitation = setup_data_invitation[3]
    membership = setup_data_invitation[4]
    invitation_service = setup_data_invitation[5]
    invitation = await invitation_service.get_invitation(str(invitation.id))
    assert membership.user_id == member.id
    assert invitation.status == MembershipStatus.ACCEPTED.value
    assert invitation.type == MembershipRequest.INVITE.value


@pytest.mark.asyncio
async def test_appoint_admin_to_company(setup_data_invitation, uow):
    owner, company, member, *_ = setup_data_invitation
    membership_service: MembershipService = MembershipService(uow)
    await membership_service.appoint_admin(str(member.id), str(company.id), owner.id)
    membership = await uow.memberships.get_membership(member.id, company.id)
    assert membership.role == UserRole.ADMIN.value


@pytest.mark.asyncio
async def test_delete_admin_from_company(setup_data_invitation, uow):
    owner, company, member, *_ = setup_data_invitation
    membership_service: MembershipService = MembershipService(uow)
    await membership_service.remove_user_from_company(
        str(company.id), str(member.id), owner.id
    )
    admin_list = await membership_service.get_admins(owner.id, str(company.id))
    assert len(admin_list.memberships) == 0


@pytest.mark.asyncio
async def test_leave_company(setup_data_invitation, uow):
    owner, company, member, *_ = setup_data_invitation
    membership_service: MembershipService = MembershipService(uow)
    await membership_service.leave_company(str(company.id), member.id)
    play_quiz_service = PlayQuizService(uow)
    assert await play_quiz_service.is_member(member.id, company.id) == False
