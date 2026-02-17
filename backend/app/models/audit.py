"""
Audit Log model - for safety, compliance, and accountability
"""
import uuid
from datetime import datetime
from sqlalchemy import Column, String, Text, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship

from app.database import Base


class AuditLog(Base):
    """
    Audit log for tracking all significant actions in the system.
    Critical for child safety, elder protection, and compliance.
    """
    __tablename__ = "audit_logs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    
    # Who performed the action
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    
    # What action was performed
    action = Column(String(100), nullable=False)  # e.g., "letter.created", "user.login"
    
    # What entity was affected
    entity_type = Column(String(50))  # e.g., "letter", "user", "organization"
    entity_id = Column(UUID(as_uuid=True))
    
    # Additional details (flexible JSON storage)
    details = Column(JSONB, default={})
    
    # Context
    ip_address = Column(String(50))
    user_agent = Column(Text)
    
    # Result
    success = Column(String(10), default="true")  # true, false
    error_message = Column(Text)
    
    # Timestamp
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    user = relationship("User")

    def __repr__(self):
        return f"<AuditLog {self.action} by {self.user_id}>"
    
    def to_dict(self):
        """Convert to dictionary for API response"""
        return {
            "id": str(self.id),
            "user_id": str(self.user_id) if self.user_id else None,
            "action": self.action,
            "entity_type": self.entity_type,
            "entity_id": str(self.entity_id) if self.entity_id else None,
            "details": self.details,
            "success": self.success,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }


# Common audit actions for consistency
class AuditActions:
    """Standard audit action names"""
    
    # Authentication
    USER_LOGIN = "user.login"
    USER_LOGOUT = "user.logout"
    USER_LOGIN_FAILED = "user.login_failed"
    PASSWORD_RESET = "user.password_reset"
    
    # User management
    USER_CREATED = "user.created"
    USER_UPDATED = "user.updated"
    USER_DEACTIVATED = "user.deactivated"
    CONSENT_GIVEN = "user.consent_given"
    
    # Organization
    ORG_CREATED = "organization.created"
    ORG_VERIFIED = "organization.verified"
    ORG_UPDATED = "organization.updated"
    
    # Letters
    LETTER_CREATED = "letter.created"
    LETTER_SUBMITTED = "letter.submitted"
    LETTER_APPROVED = "letter.approved"
    LETTER_REJECTED = "letter.rejected"
    LETTER_DELIVERED = "letter.delivered"
    LETTER_READ = "letter.read"
    
    # Voice notes
    VOICE_NOTE_UPLOADED = "voice_note.uploaded"
    VOICE_NOTE_APPROVED = "voice_note.approved"
    VOICE_NOTE_REJECTED = "voice_note.rejected"
    
    # Matches
    MATCH_CREATED = "match.created"
    MATCH_APPROVED = "match.approved"
    MATCH_PAUSED = "match.paused"
    MATCH_ENDED = "match.ended"
    
    # Moderation
    CONTENT_FLAGGED = "moderation.flagged"
    CONTENT_REVIEWED = "moderation.reviewed"
    
    # Donations
    DONATION_INITIATED = "donation.initiated"
    DONATION_COMPLETED = "donation.completed"
    DONATION_FAILED = "donation.failed"
    
    # Campaigns
    CAMPAIGN_CREATED = "campaign.created"
    CAMPAIGN_STARTED = "campaign.started"
    CAMPAIGN_ENDED = "campaign.ended"
