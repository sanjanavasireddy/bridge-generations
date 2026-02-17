"""
Match model - pairing elderly homes with orphanages
"""
import uuid
from datetime import datetime
from sqlalchemy import Column, String, Text, DateTime, Enum, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
import enum

from app.database import Base


class MatchStatus(str, enum.Enum):
    """Status of a match between organizations"""
    PENDING = "pending"      # Awaiting approval
    ACTIVE = "active"        # Currently active
    PAUSED = "paused"        # Temporarily paused
    ENDED = "ended"          # Match ended


class Match(Base):
    """
    Match model - connects an elderly home with an orphanage.
    Enables letter exchange between participants of both organizations.
    """
    __tablename__ = "matches"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    
    # Organizations in this match
    elderly_home_id = Column(UUID(as_uuid=True), ForeignKey("organizations.id"), nullable=False)
    orphanage_id = Column(UUID(as_uuid=True), ForeignKey("organizations.id"), nullable=False)
    
    # Status
    status = Column(Enum(MatchStatus), default=MatchStatus.PENDING)
    
    # Match details
    description = Column(Text)  # Notes about the match
    
    # Admin tracking
    created_by = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    approved_by = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    approved_at = Column(DateTime)
    
    # If paused or ended, reason
    status_reason = Column(Text)
    status_changed_at = Column(DateTime)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    ended_at = Column(DateTime)
    
    # Relationships
    elderly_home = relationship(
        "Organization",
        foreign_keys=[elderly_home_id],
        back_populates="elderly_home_matches"
    )
    
    orphanage = relationship(
        "Organization",
        foreign_keys=[orphanage_id],
        back_populates="orphanage_matches"
    )
    
    creator = relationship("User", foreign_keys=[created_by])
    approver = relationship("User", foreign_keys=[approved_by])
    
    # Letters exchanged in this match
    letters = relationship("Letter", back_populates="match")

    def __repr__(self):
        return f"<Match {self.id} ({self.status.value})>"
    
    def to_dict(self):
        """Convert to dictionary for API response"""
        return {
            "id": str(self.id),
            "elderly_home_id": str(self.elderly_home_id),
            "orphanage_id": str(self.orphanage_id),
            "status": self.status.value,
            "description": self.description,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "approved_at": self.approved_at.isoformat() if self.approved_at else None,
            "elderly_home": self.elderly_home.to_dict() if self.elderly_home else None,
            "orphanage": self.orphanage.to_dict() if self.orphanage else None
        }
