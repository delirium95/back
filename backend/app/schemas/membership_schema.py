import uuid
from typing import Optional

from pydantic import BaseModel, Field, ConfigDict


class MembershipDetail(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    company_id: uuid.UUID = Field(...)
    user_id: uuid.UUID = Field(...)
    role: Optional[str] = Field(...)


class MembershipList(BaseModel):
    memberships: list[MembershipDetail] = Field(...)
