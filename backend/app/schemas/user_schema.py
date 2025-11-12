from typing import Optional
from uuid import UUID

from pydantic import BaseModel, EmailStr, Field, ConfigDict, model_validator


class UserBase(BaseModel):
    first_name: str = Field(..., max_length=50)
    last_name: str = Field(..., max_length=50)
    email: Optional[EmailStr] = Field(..., min_length=5, max_length=255)
    auth0id: Optional[str] = Field(None)


class SignInRequest(BaseModel):
    email: EmailStr = Field(..., min_length=5, max_length=255)
    password: str = Field(..., min_length=8, max_length=16)


class SignUpRequest(UserBase):
    password: str = Field(..., min_length=8, max_length=16)
    password_confirm: str = Field(..., min_length=8, max_length=16)

    @model_validator(mode="after")
    def passwords_match(self):
        if self.password != self.password_confirm:
            raise ValueError("Passwords do not match")
        return self


class UserUpdateRequest(BaseModel):
    first_name: Optional[str] = Field(None, min_length=1, max_length=50)
    last_name: Optional[str] = Field(None, min_length=1, max_length=50)
    password: Optional[str] = Field(None, min_length=8, max_length=16)


class UserDetailResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID = Field(...)
    email: EmailStr = Field(..., min_length=5, max_length=255)
    full_name: str = Field(..., min_length=1, max_length=255)


class UsersListResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    users: list[UserDetailResponse] = Field(...)
