import uuid
from typing import Optional

from pydantic import BaseModel, Field, ConfigDict

from app.utils.enums import CompanyStatus


class CompanyBase(BaseModel):
    model_config = ConfigDict(from_attributes=True, arbitrary_types_allowed=True)
    name: Optional[str] = Field(..., min_length=3, max_length=50)
    description: Optional[str] = Field(..., min_length=10, max_length=255)
    owner_id: Optional[uuid.UUID] = Field(...)
    status: Optional[CompanyStatus] = Field(default=CompanyStatus.VISIBLE)


class CompanyUpdate(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    name: Optional[str] = Field(None, min_length=3, max_length=50)
    description: Optional[str] = Field(None, min_length=10, max_length=255)


class CompanyCreate(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    name: Optional[str] = Field(..., min_length=3, max_length=50)
    description: Optional[str] = Field(..., min_length=10, max_length=255)
    status: Optional[CompanyStatus] = Field(default=CompanyStatus.VISIBLE)


class CompanyDetailResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID = Field(...)
    name: str = Field(..., min_length=3, max_length=50)
    description: str = Field(..., min_length=10, max_length=255)
    owner_id: uuid.UUID = Field(...)
    status: CompanyStatus = Field(...)


class CompanyList(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    companies: list[CompanyDetailResponse] = Field(...)
