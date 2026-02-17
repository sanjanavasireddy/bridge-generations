"""
Organization model - represents old-age homes and orphanages
"""
import uuid
from datetime import datetime
from sqlalchemy import Column, String, Text, Boolean, DateTime, Enum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
import enum

from app.database import Base


class OrganizationType(str, enum.Enum):
    """Type of organization"""
    ELDERLY_HOME = "elderly_home"
    ORPHANAGE = "orphanage"


class Organization(Base):
    """
    Organization model for old-age homes and orphanages.
    These are the institutions that participate in the program.
    """
    __tablename__ = "organizations"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False)
    type = Column(Enum(OrganizationType), nullable=False)
    description = Column(Text)
    
    # Location
    address = Column(Text)
    city = Column(String(100))
    state = Column(String(100))
    country = Column(String(100), default="India")
    postal_code = Column(String(20))
    
    # Contact (Admin only - never exposed to participants)
    contact_name = Column(String(255))
    contact_email = Column(String(255))
    contact_phone = Column(String(50))
    
    # Status
    verified = Column(Boolean, default=False)
    is_active = Column(Boolean, default=True)
    
    # Capacity info
    participant_count = Column(String(50))  # e.g., "20-30 residents"
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    members = relationship("User", back_populates="organization")
    
    # Matches where this org is the elderly home
    elderly_home_matches = relationship(
        "Match",
        foreign_keys="Match.elderly_home_id",
        back_populates="elderly_home"
    )
    
    # Matches where this org is the orphanage
    orphanage_matches = relationship(
        "Match",
        foreign_keys="Match.orphanage_id", 
        back_populates="orphanage"
    )

    def __repr__(self):
        return f"<Organization {self.name} ({self.type.value})>"
    
    def to_dict(self):
        """Convert to dictionary (public fields only)"""
        return {
            "id": str(self.id),
            "name": self.name,
            "type": self.type.value,
            "description": self.description,
            "city": self.city,
            "state": self.state,
            "country": self.country,
            "verified": self.verified,
            "is_active": self.is_active,
            "participant_count": self.participant_count,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }
