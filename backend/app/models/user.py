"""
User model - represents all users in the system
"""
import uuid
from datetime import datetime
from sqlalchemy import Column, String, Text, Boolean, DateTime, Enum, ForeignKey, Integer
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
import enum

from app.database import Base


class UserRole(str, enum.Enum):
    """User roles with different permissions"""
    ADMIN = "admin"           # Platform administrators
    VOLUNTEER = "volunteer"   # Organization volunteers
    ELDERLY = "elderly"       # Elderly participants
    CHILD = "child"          # Child participants


class User(Base):
    """
    User model for all participants in the platform.
    Privacy-first design: real names stored but display names shown.
    """
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    organization_id = Column(UUID(as_uuid=True), ForeignKey("organizations.id"), nullable=True)
    
    # Role
    role = Column(Enum(UserRole), nullable=False)
    
    # Personal info (private - never exposed publicly)
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100))
    
    # Public identity (what others see)
    display_name = Column(String(100))  # e.g., "Grandma Lily", "Little Artist Sam"
    avatar_id = Column(Integer, default=1)  # Pre-designed avatar selection (1-20)
    
    # Demographics (optional, for matching)
    age_range = Column(String(20))  # e.g., "70-80", "8-10"
    interests = Column(Text)  # Comma-separated interests
    languages = Column(String(255))  # Languages they speak
    
    # Authentication
    email = Column(String(255), unique=True, index=True)
    password_hash = Column(String(255))
    
    # Consent (critical for compliance)
    consent_given = Column(Boolean, default=False)
    consent_date = Column(DateTime)
    guardian_consent = Column(Boolean)  # Required for children
    guardian_name = Column(String(255))  # For children
    guardian_email = Column(String(255))  # For children
    
    # Accessibility preferences
    accessibility_preferences = Column(JSONB, default={
        "font_size": "medium",  # small, medium, large, extra-large
        "high_contrast": False,
        "voice_enabled": False,
        "text_to_speech": False,
        "reduce_motion": False
    })
    
    # Status
    is_active = Column(Boolean, default=True)
    is_verified = Column(Boolean, default=False)
    last_active_at = Column(DateTime)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    organization = relationship("Organization", back_populates="members")
    
    # Letters sent by this user
    sent_letters = relationship(
        "Letter",
        foreign_keys="Letter.sender_id",
        back_populates="sender"
    )
    
    # Letters received by this user
    received_letters = relationship(
        "Letter",
        foreign_keys="Letter.recipient_id",
        back_populates="recipient"
    )
    
    # Voice notes created by this user
    voice_notes = relationship("VoiceNote", back_populates="user")
    
    # Media attachments uploaded by this user
    media_attachments = relationship("MediaAttachment", back_populates="user")

    def __repr__(self):
        return f"<User {self.display_name or self.first_name} ({self.role.value})>"
    
    def to_dict(self, include_private=False):
        """
        Convert to dictionary.
        By default, only returns public information.
        """
        data = {
            "id": str(self.id),
            "display_name": self.display_name or f"{self.first_name}",
            "avatar_id": self.avatar_id,
            "role": self.role.value,
            "age_range": self.age_range,
            "interests": self.interests,
            "is_active": self.is_active,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }
        
        if include_private:
            data.update({
                "first_name": self.first_name,
                "last_name": self.last_name,
                "email": self.email,
                "organization_id": str(self.organization_id) if self.organization_id else None,
                "consent_given": self.consent_given,
                "accessibility_preferences": self.accessibility_preferences,
                "last_active_at": self.last_active_at.isoformat() if self.last_active_at else None
            })
        
        return data
    
    def to_public_dict(self):
        """Return only publicly safe information"""
        return {
            "id": str(self.id),
            "display_name": self.display_name or "Anonymous",
            "avatar_id": self.avatar_id,
            "age_range": self.age_range,
            "interests": self.interests
        }
