"""
Authentication schemas
"""
from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class Token(BaseModel):
    """JWT Token response"""
    access_token: str
    refresh_token: Optional[str] = None
    token_type: str = "bearer"
    expires_in: int  # seconds


class TokenPayload(BaseModel):
    """JWT Token payload"""
    sub: str  # user_id
    role: str
    exp: datetime
    iat: datetime
    type: str = "access"  # access or refresh


class RefreshToken(BaseModel):
    """Refresh token request"""
    refresh_token: str


class PasswordReset(BaseModel):
    """Password reset request"""
    email: str


class PasswordResetConfirm(BaseModel):
    """Password reset confirmation"""
    token: str
    new_password: str


class PasswordChange(BaseModel):
    """Password change (when logged in)"""
    current_password: str
    new_password: str
