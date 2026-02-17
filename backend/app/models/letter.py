"""
Letter, VoiceNote, and MediaAttachment models - core communication features
"""
import uuid
from datetime import datetime
from sqlalchemy import Column, String, Text, Boolean, DateTime, Enum, ForeignKey, Integer
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
import enum

from app.database import Base


class LetterType(str, enum.Enum):
    """Type of letter content"""
    TEXT = "text"
    HANDWRITTEN = "handwritten"  # Uploaded handwritten letter image
    DRAWING = "drawing"  # Digital drawing


class LetterStatus(str, enum.Enum):
    """Letter moderation status"""
    DRAFT = "draft"
    PENDING_REVIEW = "pending_review"
    APPROVED = "approved"
    REJECTED = "rejected"
    DELIVERED = "delivered"


class ContentStatus(str, enum.Enum):
    """Status for voice notes and media"""
    PENDING_REVIEW = "pending_review"
    APPROVED = "approved"
    REJECTED = "rejected"


class Letter(Base):
    """
    Letter model - the core communication unit between generations.
    All letters require moderation before delivery.
    """
    __tablename__ = "letters"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    
    # Participants
    sender_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    recipient_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    match_id = Column(UUID(as_uuid=True), ForeignKey("matches.id"), nullable=True)
    
    # Content
    subject = Column(String(255))  # Optional subject line
    content = Column(Text, nullable=False)
    letter_type = Column(Enum(LetterType), default=LetterType.TEXT)
    
    # For handwritten/drawing uploads
    image_url = Column(String(500))
    
    # Moderation
    status = Column(Enum(LetterStatus), default=LetterStatus.DRAFT)
    moderation_notes = Column(Text)  # Admin notes (never shown to users)
    moderated_by = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    moderated_at = Column(DateTime)
    
    # Threading (for replies)
    parent_letter_id = Column(UUID(as_uuid=True), ForeignKey("letters.id"))
    
    # Campaign association
    campaign_id = Column(UUID(as_uuid=True), ForeignKey("campaigns.id"))
    
    # Read status
    is_read = Column(Boolean, default=False)
    read_at = Column(DateTime)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    delivered_at = Column(DateTime)
    
    # Relationships
    sender = relationship(
        "User",
        foreign_keys=[sender_id],
        back_populates="sent_letters"
    )
    
    recipient = relationship(
        "User",
        foreign_keys=[recipient_id],
        back_populates="received_letters"
    )
    
    moderator = relationship("User", foreign_keys=[moderated_by])
    
    match = relationship("Match", back_populates="letters")
    campaign = relationship("Campaign", back_populates="letters")
    
    # Replies
    replies = relationship("Letter", backref="parent_letter", remote_side=[id])
    
    # Attached media
    voice_notes = relationship("VoiceNote", back_populates="letter")
    media_attachments = relationship("MediaAttachment", back_populates="letter")

    def __repr__(self):
        return f"<Letter {self.id} from {self.sender_id} ({self.status.value})>"
    
    def to_dict(self, include_content=True):
        """Convert to dictionary for API response"""
        data = {
            "id": str(self.id),
            "sender_id": str(self.sender_id),
            "recipient_id": str(self.recipient_id) if self.recipient_id else None,
            "subject": self.subject,
            "letter_type": self.letter_type.value,
            "status": self.status.value,
            "is_read": self.is_read,
            "has_voice_note": len(self.voice_notes) > 0 if self.voice_notes else False,
            "has_attachments": len(self.media_attachments) > 0 if self.media_attachments else False,
            "campaign_id": str(self.campaign_id) if self.campaign_id else None,
            "parent_letter_id": str(self.parent_letter_id) if self.parent_letter_id else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "delivered_at": self.delivered_at.isoformat() if self.delivered_at else None
        }
        
        if include_content:
            data["content"] = self.content
            data["image_url"] = self.image_url
        
        return data


class VoiceNote(Base):
    """
    Voice note attachment for letters.
    Allows elderly to record voice messages for children.
    """
    __tablename__ = "voice_notes"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    letter_id = Column(UUID(as_uuid=True), ForeignKey("letters.id"), nullable=False)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    
    # File info
    file_url = Column(String(500), nullable=False)
    file_name = Column(String(255))
    file_size = Column(Integer)  # in bytes
    duration_seconds = Column(Integer)
    
    # Accessibility - auto-generated transcript
    transcript = Column(Text)
    
    # Moderation
    status = Column(Enum(ContentStatus), default=ContentStatus.PENDING_REVIEW)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    letter = relationship("Letter", back_populates="voice_notes")
    user = relationship("User", back_populates="voice_notes")

    def __repr__(self):
        return f"<VoiceNote {self.id} ({self.duration_seconds}s)>"
    
    def to_dict(self):
        """Convert to dictionary for API response"""
        return {
            "id": str(self.id),
            "letter_id": str(self.letter_id),
            "file_url": self.file_url,
            "duration_seconds": self.duration_seconds,
            "transcript": self.transcript,
            "status": self.status.value,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }


class MediaAttachment(Base):
    """
    Media attachments (photos, drawings) for letters.
    """
    __tablename__ = "media_attachments"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    letter_id = Column(UUID(as_uuid=True), ForeignKey("letters.id"), nullable=False)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    
    # File info
    file_url = Column(String(500), nullable=False)
    file_name = Column(String(255))
    file_type = Column(String(50))  # photo, drawing, document
    file_size = Column(Integer)  # in bytes
    mime_type = Column(String(100))
    
    # Accessibility
    alt_text = Column(Text)  # Description for screen readers
    
    # Moderation
    status = Column(Enum(ContentStatus), default=ContentStatus.PENDING_REVIEW)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    letter = relationship("Letter", back_populates="media_attachments")
    user = relationship("User", back_populates="media_attachments")

    def __repr__(self):
        return f"<MediaAttachment {self.id} ({self.file_type})>"
    
    def to_dict(self):
        """Convert to dictionary for API response"""
        return {
            "id": str(self.id),
            "letter_id": str(self.letter_id),
            "file_url": self.file_url,
            "file_type": self.file_type,
            "alt_text": self.alt_text,
            "status": self.status.value,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }
