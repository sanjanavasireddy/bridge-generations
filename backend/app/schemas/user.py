"""
User schemas for request/response validation
"""
from pydantic import BaseModel, EmailStr, Field
from typing import Optional, Dict, Any
from datetime import datetime
from uuid import UUID


class AccessibilityPreferences(BaseModel):
    """User accessibility settings"""
    font_size: str = Field(default="medium", description="Font size preference: small, medium, large, extra-large")
    high_contrast: bool = Field(default=False, description="Enable high contrast mode")
    voice_enabled: bool = Field(default=False, description="Enable voice input")
    text_to_speech: bool = Field(default=False, description="Enable text-to-speech")
    reduce_motion: bool = Field(default=False, description="Reduce animations")


class UserBase(BaseModel):
    """Base user schema with common fields"""
    first_name: str = Field(..., min_length=1, max_length=100)
    last_name: Optional[str] = Field(None, max_length=100)
    display_name: Optional[str] = Field(None, max_length=100)
    avatar_id: int = Field(default=1, ge=1, le=20)
    age_range: Optional[str] = Field(None, max_length=20)
    interests: Optional[str] = None
    languages: Optional[str] = Field(default="English", max_length=255)


class UserCreate(UserBase):
    """Schema for creating a new user"""
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=100)
    role: str = Field(..., description="User role: admin, volunteer, elderly, child")
    organization_id: Optional[UUID] = None
    
    # Consent fields
    consent_given: bool = Field(default=False)
    guardian_consent: Optional[bool] = None  # Required for children
    guardian_name: Optional[str] = Field(None, max_length=255)
    guardian_email: Optional[EmailStr] = None
    
    # Accessibility
    accessibility_preferences: Optional[AccessibilityPreferences] = None


class UserUpdate(BaseModel):
    """Schema for updating a user"""
    first_name: Optional[str] = Field(None, min_length=1, max_length=100)
    last_name: Optional[str] = Field(None, max_length=100)
    display_name: Optional[str] = Field(None, max_length=100)
    avatar_id: Optional[int] = Field(None, ge=1, le=20)
    age_range: Optional[str] = Field(None, max_length=20)
    interests: Optional[str] = None
    languages: Optional[str] = Field(None, max_length=255)
    accessibility_preferences: Optional[AccessibilityPreferences] = None


class UserLogin(BaseModel):
    """Schema for user login"""
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    """Schema for user response (private - includes email)"""
    id: UUID
    organization_id: Optional[UUID]
    role: str
    first_name: str
    last_name: Optional[str]
    display_name: Optional[str]
    avatar_id: int
    age_range: Optional[str]
    interests: Optional[str]
    languages: Optional[str]
    email: str
    consent_given: bool
    accessibility_preferences: Optional[Dict[str, Any]]
    is_active: bool
    created_at: datetime
    last_active_at: Optional[datetime]

    class Config:
        from_attributes = True


class UserPublicResponse(BaseModel):
    """Schema for public user info (privacy-safe)"""
    id: UUID
    display_name: Optional[str]
    avatar_id: int
    age_range: Optional[str]
    interests: Optional[str]

    class Config:
        from_attributes = True


class UserListResponse(BaseModel):
    """Schema for paginated user list"""
    users: list[UserResponse]
    total: int
    page: int
    per_page: int


class ConsentUpdate(BaseModel):
    """Schema for consent update"""
    consent_given: bool
    guardian_consent: Optional[bool] = None
    guardian_name: Optional[str] = None
    guardian_email: Optional[EmailStr] = None
