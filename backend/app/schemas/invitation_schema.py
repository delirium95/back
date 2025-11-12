import uuid
from typing import Optional

from pydantic import BaseModel, Field, ConfigDict

from app.utils.enums.enums import MembershipStatus


class InvitationBase(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    company_id: uuid.UUID = Field(..., description="Company name")
    receiver_id: uuid.UUID = Field(..., description="Receiver email")
    sender_id: uuid.UUID = Field(..., description="Owner email")
    status: str = Field(MembershipStatus.PENDING.value, description="Invitation status")
    type: str = Field(None, description="Invitation type")


class InvitationCreate(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    company_id: uuid.UUID = Field(..., description="Company name")
    receiver_id: Optional[uuid.UUID] = Field(None, description="Receiver id")
    sender_id: Optional[uuid.UUID] = Field(None, description="Owner id")
    status: str = Field(MembershipStatus.PENDING.value, description="Invitation status")
    type: str = Field(None, description="Invitation type")


class InvitationUpdate(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    company_id: Optional[uuid.UUID] = Field(..., description="Company name")
    receiver_id: Optional[uuid.UUID] = Field(..., description="Receiver email")
    sender_id: Optional[uuid.UUID] = Field(..., description="Owner email")
    status: Optional[str] = Field(
        MembershipStatus.PENDING.value, description="Invitation status"
    )
    type: Optional[str] = Field(None, description="Invitation type")


class InvitationResponse(InvitationBase):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID = Field(..., description="Invitation id")


class InvitationsListResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    invitations: list[InvitationResponse] = Field(...)
