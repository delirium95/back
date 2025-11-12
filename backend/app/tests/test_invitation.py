import pytest

from app.models import Membership
from app.schemas import SignUpRequest, InvitationCreate
from app.services import (
    UserService,
)
from app.utils.enums import MembershipRequest, MembershipStatus


@pytest.mark.asyncio
async def test_get_user_invitations(setup_data_invitation):
    member = setup_data_invitation[2]
    invitation_service = setup_data_invitation[5]
    invitations = await invitation_service.get_user_invitations(member.id)
    assert len(invitations.invitations) != 0


@pytest.mark.asyncio
async def test_create_request(setup_data_invitation, uow):
    member_data = SignUpRequest(
        first_name="member123",
        last_name="member",
        email="abc112323ads@gmail.com",
        password="lolka901",
        password_confirm="lolka901",
    )
    user_service = UserService(uow)
    sender = await user_service.create_user(member_data)
    owner = setup_data_invitation[0]
    company = setup_data_invitation[1]
    invitation_service = setup_data_invitation[5]
    request_data = InvitationCreate(
        company_id=company.id,
        receiver_id=owner.id,
        sender_id=sender.id,
        type=MembershipRequest.REQUEST.value,
    )
    request = await invitation_service.create_request(request_data, sender.id)
    assert request.receiver_id == owner.id


@pytest.mark.asyncio
async def test_create_request_get_exception(setup_data_invitation, uow):
    member_data = SignUpRequest(
        first_name="member123",
        last_name="member",
        email="abcdas112323ads@gmail.com",
        password="lolka901",
        password_confirm="lolka901",
    )
    user_service = UserService(uow)
    sender = await user_service.create_user(member_data)
    owner = setup_data_invitation[0]
    company = setup_data_invitation[1]
    invitation_service = setup_data_invitation[5]
    request_data = InvitationCreate(
        company_id=company.id,
        receiver_id=owner.id,
        sender_id=sender.id,
        type=MembershipRequest.REQUEST.value,
    )
    membership = await uow.memberships.create(
        Membership(company_id=company.id, user_id=sender.id)
    )
    with pytest.raises(Exception):
        request = await invitation_service.create_request(request_data, sender.id)


@pytest.mark.asyncio
async def test_get_user_requests(setup_data_invitation, uow):
    member_data = SignUpRequest(
        first_name="member123",
        last_name="member",
        email="abc112312323ads@gmail.com",
        password="lolka901",
        password_confirm="lolka901",
    )
    user_service = UserService(uow)
    sender = await user_service.create_user(member_data)
    owner = setup_data_invitation[0]
    company = setup_data_invitation[1]
    invitation_service = setup_data_invitation[5]
    request_data = InvitationCreate(
        company_id=company.id,
        receiver_id=owner.id,
        sender_id=sender.id,
        type=MembershipRequest.REQUEST.value,
    )
    request = await invitation_service.create_request(request_data, sender.id)
    requests = await invitation_service.get_user_requests(sender.id)
    assert requests.invitations is not None


@pytest.mark.asyncio
async def test_get_pending_requests(setup_data_invitation, uow):
    member_data = SignUpRequest(
        first_name="member123",
        last_name="member",
        email="abc9112312323ads@gmail.com",
        password="lolka901",
        password_confirm="lolka901",
    )
    user_service = UserService(uow)
    sender = await user_service.create_user(member_data)
    owner = setup_data_invitation[0]
    company = setup_data_invitation[1]
    company_service = setup_data_invitation[6]
    invitation_service = setup_data_invitation[5]
    request_data = InvitationCreate(
        company_id=company.id,
        receiver_id=owner.id,
        sender_id=sender.id,
        type=MembershipRequest.REQUEST.value,
    )
    request = await invitation_service.create_request(request_data, sender.id)
    requests = await invitation_service.get_pending_requests(
        owner.id, str(company.id), company_service
    )
    assert requests.invitations is not None


@pytest.mark.asyncio
async def test_get_sent_invitations(setup_data_invitation, uow):
    owner = setup_data_invitation[0]
    invitation_service = setup_data_invitation[5]
    invitations = await invitation_service.get_sent_invitations(owner.id)
    assert len(invitations.invitations) != 0


@pytest.mark.asyncio
async def test_cancel_invitation(setup_data_invitation, uow):
    member_data = SignUpRequest(
        first_name="member123",
        last_name="member",
        email="abc911231232d3ads@gmail.com",
        password="lolka901",
        password_confirm="lolka901",
    )
    user_service = UserService(uow)
    company = setup_data_invitation[1]
    owner = setup_data_invitation[0]
    invitation_service = setup_data_invitation[5]
    user = await user_service.create_user(member_data)
    invitation_data = InvitationCreate(
        company_id=company.id,
        receiver_id=user.id,
        sender_id=owner.id,
        type=MembershipRequest.INVITE.value,
    )
    _invitation = await invitation_service.create_invitation(invitation_data, owner.id)
    await invitation_service.cancel_invitation(str(_invitation.id), owner.id)
    with pytest.raises(Exception):
        deleted_invitation = await invitation_service.get_invitation(
            str(_invitation.id)
        )


@pytest.mark.asyncio
async def test_decline_invitation(setup_data_invitation, uow):
    member_data = SignUpRequest(
        first_name="member123",
        last_name="member",
        email="adigmmm@gmail.com",
        password="lolka901",
        password_confirm="lolka901",
    )
    user_service = UserService(uow)
    company = setup_data_invitation[1]
    owner = setup_data_invitation[0]
    invitation_service = setup_data_invitation[5]
    user = await user_service.create_user(member_data)
    invitation_data = InvitationCreate(
        company_id=company.id,
        receiver_id=user.id,
        sender_id=owner.id,
        type=MembershipRequest.INVITE.value,
    )
    _invitation = await invitation_service.create_invitation(invitation_data, owner.id)
    await invitation_service.decline_invitation(str(_invitation.id), user.id)
    declined_invitation = await invitation_service.get_invitation(str(_invitation.id))
    assert declined_invitation.status == MembershipStatus.REJECTED.value


@pytest.mark.asyncio
async def test_decline_request(setup_data_invitation, uow):
    member_data = SignUpRequest(
        first_name="member123",
        last_name="member",
        email="adigmdmm@gmail.com",
        password="lolka901",
        password_confirm="lolka901",
    )
    user_service = UserService(uow)
    company = setup_data_invitation[1]
    owner = setup_data_invitation[0]
    invitation_service = setup_data_invitation[5]
    user = await user_service.create_user(member_data)
    invitation_data = InvitationCreate(
        company_id=company.id,
        receiver_id=user.id,
        sender_id=owner.id,
        type=MembershipRequest.REQUEST.value,
    )
    _request = await invitation_service.create_request(invitation_data, user.id)
    await invitation_service.decline_request(str(_request.id), user.id)
    declined_request = await invitation_service.get_invitation(str(_request.id))
    assert declined_request.status == MembershipStatus.REJECTED.value
