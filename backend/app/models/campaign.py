"""
Campaign model - festival/event-based letter campaigns
"""
import uuid
from datetime import datetime, date
from sqlalchemy import Column, String, Text, Boolean, DateTime, Date
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.database import Base


class Campaign(Base):
    """
    Campaign model for themed letter-writing events.
    E.g., "Letters of Love" for Valentine's, "Gratitude Week", "Diwali Wishes"
    """
    __tablename__ = "campaigns"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    
    # Campaign info
    name = Column(String(255), nullable=False)
    slug = Column(String(100), unique=True)  # URL-friendly identifier
    description = Column(Text)
    
    # Theme
    theme = Column(String(100))  # e.g., "Diwali", "Christmas", "Gratitude"
    theme_color = Column(String(7))  # Hex color for UI theming
    banner_image_url = Column(String(500))
    
    # Guided prompts for participants
    prompt_template = Column(Text)  # Writing prompt to help participants
    
    # Example prompts stored as JSON-like text
    sample_prompts = Column(Text)  # Multiple prompts, one per line
    
    # Duration
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)
    
    # Status
    is_active = Column(Boolean, default=True)
    is_featured = Column(Boolean, default=False)  # Show on homepage
    
    # Stats (denormalized for quick access)
    letter_count = Column(String(20), default="0")
    participant_count = Column(String(20), default="0")
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    letters = relationship("Letter", back_populates="campaign")

    def __repr__(self):
        return f"<Campaign {self.name}>"
    
    @property
    def is_ongoing(self):
        """Check if campaign is currently running"""
        today = date.today()
        return self.start_date <= today <= self.end_date and self.is_active
    
    @property
    def days_remaining(self):
        """Days left in the campaign"""
        if not self.is_ongoing:
            return 0
        return (self.end_date - date.today()).days
    
    def to_dict(self):
        """Convert to dictionary for API response"""
        return {
            "id": str(self.id),
            "name": self.name,
            "slug": self.slug,
            "description": self.description,
            "theme": self.theme,
            "theme_color": self.theme_color,
            "banner_image_url": self.banner_image_url,
            "prompt_template": self.prompt_template,
            "start_date": self.start_date.isoformat() if self.start_date else None,
            "end_date": self.end_date.isoformat() if self.end_date else None,
            "is_active": self.is_active,
            "is_featured": self.is_featured,
            "is_ongoing": self.is_ongoing,
            "days_remaining": self.days_remaining,
            "letter_count": self.letter_count,
            "participant_count": self.participant_count,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }
