"""
Organization schemas for request/response validation
"""
from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime
from uuid import UUID


class OrganizationBase(BaseModel):
    """Base organization schema"""
    name: str = Field(..., min_length=2, max_length=255)
    type: str = Field(..., description="Organization type: elderly_home or orphanage")
    description: Optional[str] = None
    
    # Location
    address: Optional[str] = None
    city: Optional[str] = Field(None, max_length=100)
    state: Optional[str] = Field(None, max_length=100)
    country: str = Field(default="India", max_length=100)
    postal_code: Optional[str] = Field(None, max_length=20)
    
    # Capacity
    participant_count: Optional[str] = Field(None, max_length=50)


class OrganizationCreate(OrganizationBase):
    """Schema for creating an organization"""
    # Contact info (private)
    contact_name: Optional[str] = Field(None, max_length=255)
    contact_email: Optional[EmailStr] = None
    contact_phone: Optional[str] = Field(None, max_length=50)


class OrganizationUpdate(BaseModel):
    """Schema for updating an organization"""
    name: Optional[str] = Field(None, min_length=2, max_length=255)
    description: Optional[str] = None
    address: Optional[str] = None
    city: Optional[str] = Field(None, max_length=100)
    state: Optional[str] = Field(None, max_length=100)
    country: Optional[str] = Field(None, max_length=100)
    postal_code: Optional[str] = Field(None, max_length=20)
    contact_name: Optional[str] = Field(None, max_length=255)
    contact_email: Optional[EmailStr] = None
    contact_phone: Optional[str] = Field(None, max_length=50)
    participant_count: Optional[str] = Field(None, max_length=50)
    is_active: Optional[bool] = None


class OrganizationResponse(BaseModel):
    """Schema for organization response (public)"""
    id: UUID
    name: str
    type: str
    description: Optional[str]
    city: Optional[str]
    state: Optional[str]
    country: Optional[str]
    verified: bool
    is_active: bool
    participant_count: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


class OrganizationAdminResponse(OrganizationResponse):
    """Schema for organization response (admin - includes private info)"""
    address: Optional[str]
    postal_code: Optional[str]
    contact_name: Optional[str]
    contact_email: Optional[str]
    contact_phone: Optional[str]

    class Config:
        from_attributes = True


class OrganizationListResponse(BaseModel):
    """Schema for paginated organization list"""
    organizations: list[OrganizationResponse]
    total: int
    page: int
    per_page: int


class VerifyOrganization(BaseModel):
    """Schema for verifying an organization"""
    verified: bool
    notes: Optional[str] = None
