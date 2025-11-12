import logging
import uuid

from app.db import UnitOfWork
from app.models import Invitation
from app.models.membership import Membership
from app.schemas.invitation_schema import (
    InvitationsListResponse,
    InvitationCreate,
    InvitationUpdate,
)
from app.utils.enums.enums import MembershipStatus, MembershipRequest
from app.utils.exceptions import (
    WrongOwnerException,
    InvalidIdException,
    WrongReceiverException,
    WrongMembershipException,
    UserIsMemberException,
    WrongActionException,
    ModelDoesntExistException,
)
from app.utils.exceptions.exceptions import (
    WrongInvitationTypeException,
    CompanyNotExistException,
    WrongSenderException,
    WrongInvitationException,
    WrongRequestException,
)


class InvitationService:
    def __init__(self, uow: UnitOfWork):
        self.uow = uow

    async def get_invitation(self, invitation_id: str):
        try:
            invitation_uuid = uuid.UUID(invitation_id)
        except ValueError:
            logging.error(f"Invalid id: {invitation_id}")
            raise InvalidIdException
        async with self.uow as uow:
            invitation = await uow.invitations.get_by_id(invitation_uuid)
            if not invitation:
                raise WrongInvitationException
            return invitation

    async def get_user_invitations(self, user_uuid: uuid.UUID):
        async with self.uow as uow:
            orm_invitations = await uow.invitations.get_user_invitations(user_uuid)
            return InvitationsListResponse(invitations=orm_invitations)

    async def get_user_requests(self, user_uuid: uuid.UUID):
        async with self.uow as uow:
            orm_invitations = await uow.invitations.get_user_requests(user_uuid)
            return InvitationsListResponse(invitations=orm_invitations)

    async def get_pending_requests(
        self, owner_uuid: uuid.UUID, company_uuid, company_service
    ):
        company = await company_service.get_company(company_uuid, owner_uuid)
        async with self.uow as uow:
            orm_invitations = await uow.invitations.get_pending_requests(owner_uuid)
            return InvitationsListResponse(invitations=orm_invitations)

    async def get_sent_invitations(self, user_uuid: uuid.UUID):
        async with self.uow as uow:
            orm_invitations = await uow.invitations.get_sent_invitations(user_uuid)
            return InvitationsListResponse(invitations=orm_invitations)

    async def create_invitation(self, data: InvitationCreate, user_uuid: uuid.UUID):
        if data.type == MembershipRequest.REQUEST.value:
            raise WrongInvitationTypeException
        data.sender_id = user_uuid
        if data.sender_id == data.receiver_id:
            raise WrongReceiverException
        async with self.uow as uow:
            company = await uow.companies.get_company(data.company_id)
            if not company:
                raise CompanyNotExistException
            if company.owner_id != data.sender_id:
                raise WrongSenderException
            receiver = await uow.users.get_by_id(data.receiver_id)
            if not receiver:
                raise InvalidIdException
            if any(m.user_id == receiver.id for m in company.memberships):
                raise UserIsMemberException
        new_invitation = await uow.invitations.create(Invitation(**data.model_dump()))
        logging.info(f"Created new invitation:{new_invitation.id}")
        return new_invitation

    async def create_request(self, data: InvitationCreate, user_uuid: uuid.UUID):
        if data.type == MembershipRequest.INVITE.value:
            raise WrongInvitationTypeException
        data.sender_id = user_uuid
        async with self.uow as uow:
            company = await uow.companies.get_company(data.company_id)
            if not company:
                raise CompanyNotExistException
            data.receiver_id = company.owner_id
            if company.owner_id == data.sender_id:
                raise WrongSenderException
            if any(m.user_id == data.sender_id for m in company.memberships):
                raise WrongMembershipException
            new_invitation = await uow.invitations.create(
                Invitation(**data.model_dump())
            )
            logging.info(f"Created new invitation:{new_invitation.id}")
            return new_invitation

    async def cancel_invitation(self, invitation_id: str, user_uuid: uuid.UUID):
        try:
            invitation_uuid = uuid.UUID(invitation_id)
        except ValueError:
            logging.error(f"Invalid id: {invitation_id}")
            raise InvalidIdException
        async with self.uow as uow:
            invitation = await uow.invitations.get_by_id(invitation_uuid)
            if not invitation:
                raise WrongInvitationException
            if invitation.sender_id != user_uuid:
                raise WrongOwnerException
            if invitation.status == MembershipStatus.ACCEPTED.value:
                raise WrongActionException
            await uow.invitations.delete(invitation_uuid)
            logging.info(f"Deleted invitation:{invitation_id}")

    async def update_invitation(
        self, invitation_id: str, data: InvitationUpdate, user_uuid: uuid.UUID
    ):
        if user_uuid != data.sender_id:
            raise WrongSenderException
        invitation = await self.get_invitation(invitation_id)
        if not invitation:
            raise WrongInvitationException
        async with self.uow as uow:
            updated_invitation = await uow.invitations.update(
                invitation.id, data.model_dump(exclude_unset=True)
            )
            logging.info(f"Updated invitation:{updated_invitation.id}")
            return updated_invitation

    async def accept_invitation(
        self, invitation_id: str, user_uuid: uuid.UUID, company_service
    ):
        try:
            invitation_uuid = uuid.UUID(invitation_id)
        except ValueError:
            logging.error(f"Invalid id: {invitation_id}")
            raise InvalidIdException
        async with self.uow as uow:
            invitation = await uow.invitations.get_by_id(invitation_uuid)
            if (
                invitation.status == MembershipStatus.ACCEPTED.value
                or invitation.status == MembershipStatus.REJECTED.value
            ):
                raise WrongInvitationException
            company = await company_service.get_company(
                str(invitation.company_id), invitation.sender_id
            )
            if any(m.user_id == invitation.receiver_id for m in company.memberships):
                raise WrongMembershipException
            if invitation.type == MembershipRequest.INVITE.value:
                if user_uuid != invitation.receiver_id:
                    raise WrongReceiverException
                invitation = await uow.invitations.update(
                    invitation_uuid, data={"status": MembershipStatus.ACCEPTED.value}
                )
                return await uow.memberships.create(
                    Membership(
                        company_id=invitation.company_id,
                        user_id=invitation.receiver_id,
                    )
                )
            else:
                raise WrongInvitationTypeException

    async def accept_request(self, invitation_id: str, user_uuid: uuid.UUID):
        try:
            invitation_uuid = uuid.UUID(invitation_id)
        except ValueError:
            logging.error(f"Invalid id: {invitation_id}")
            raise InvalidIdException
        async with self.uow as uow:
            invitation = await uow.invitations.get_by_id(invitation_uuid)
            if not invitation:
                raise ModelDoesntExistException
            if (
                invitation.status == MembershipStatus.ACCEPTED.value
                or invitation.status == MembershipStatus.REJECTED.value
            ):
                raise WrongRequestException
            company = await uow.companies.get_company(invitation.company_id)
            if not company:
                raise CompanyNotExistException
            if any(m.user_id == invitation.sender_id for m in company.memberships):
                raise WrongMembershipException
            if invitation.type == MembershipRequest.REQUEST.value:
                if user_uuid != company.owner_id:
                    raise WrongOwnerException
                await uow.invitations.update(
                    invitation_uuid, data={"status": MembershipStatus.ACCEPTED.value}
                )
                return await uow.memberships.create(
                    Membership(
                        company_id=invitation.company_id,
                        user_id=invitation.sender_id,
                    )
                )
            else:
                raise WrongInvitationTypeException

    async def decline_invitation(self, invitation_id: str, user_uuid: uuid.UUID):
        try:
            invitation_uuid = uuid.UUID(invitation_id)
        except ValueError:
            logging.error(f"Invalid id: {invitation_id}")
            raise InvalidIdException
        async with self.uow as uow:
            invitation = await uow.invitations.get_by_id(invitation_uuid)
            company = await uow.companies.get_by_id(invitation.company_id)
            if not invitation:
                raise WrongInvitationException
            if not company:
                raise CompanyNotExistException
            if invitation.type == MembershipRequest.INVITE.value:
                if user_uuid != invitation.receiver_id:
                    raise WrongReceiverException
                if company.owner_id != invitation.sender_id:
                    raise WrongOwnerException
                await uow.invitations.update(
                    invitation_uuid, data={"status": MembershipStatus.REJECTED.value}
                )

    async def decline_request(self, invitation_id: str, user_uuid: uuid.UUID):
        try:
            invitation_uuid = uuid.UUID(invitation_id)
        except ValueError:
            logging.error(f"Invalid id: {invitation_id}")
            raise InvalidIdException
        async with self.uow as uow:
            invitation = await uow.invitations.get_by_id(invitation_uuid)
            company = await uow.companies.get_by_id(invitation.company_id)
            if not invitation:
                raise WrongRequestException
            if not company:
                raise CompanyNotExistException
            if invitation.type == MembershipRequest.REQUEST.value:
                if user_uuid != invitation.sender_id:
                    raise WrongSenderException
                if company.owner_id != invitation.receiver_id:
                    raise WrongReceiverException
                await uow.invitations.update(
                    invitation_uuid, data={"status": MembershipStatus.REJECTED.value}
                )
            else:
                raise WrongInvitationTypeException
