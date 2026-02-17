"""
Letter, VoiceNote, and MediaAttachment schemas
"""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from uuid import UUID


# ============== Letter Schemas ==============

class LetterBase(BaseModel):
    """Base letter schema"""
    subject: Optional[str] = Field(None, max_length=255)
    content: str = Field(..., min_length=1, max_length=5000)
    letter_type: str = Field(default="text", description="Type: text, handwritten, drawing")


class LetterCreate(LetterBase):
    """Schema for creating a letter"""
    recipient_id: Optional[UUID] = None
    match_id: Optional[UUID] = None
    campaign_id: Optional[UUID] = None
    parent_letter_id: Optional[UUID] = None  # For replies
    image_url: Optional[str] = None  # For handwritten/drawing uploads


class LetterUpdate(BaseModel):
    """Schema for updating a draft letter"""
    subject: Optional[str] = Field(None, max_length=255)
    content: Optional[str] = Field(None, min_length=1, max_length=5000)
    image_url: Optional[str] = None


class LetterSubmit(BaseModel):
    """Schema for submitting a letter for review"""
    letter_id: UUID


class LetterModerate(BaseModel):
    """Schema for moderating a letter"""
    action: str = Field(..., description="Action: approve or reject")
    moderation_notes: Optional[str] = None


class VoiceNoteResponse(BaseModel):
    """Schema for voice note in letter response"""
    id: UUID
    file_url: str
    duration_seconds: Optional[int]
    transcript: Optional[str]
    status: str
    created_at: datetime

    class Config:
        from_attributes = True


class MediaAttachmentResponse(BaseModel):
    """Schema for media attachment in letter response"""
    id: UUID
    file_url: str
    file_type: Optional[str]
    alt_text: Optional[str]
    status: str
    created_at: datetime

    class Config:
        from_attributes = True


class SenderInfo(BaseModel):
    """Sender information (privacy-safe)"""
    id: UUID
    display_name: Optional[str]
    avatar_id: int

    class Config:
        from_attributes = True


class LetterResponse(BaseModel):
    """Schema for letter response"""
    id: UUID
    sender_id: UUID
    recipient_id: Optional[UUID]
    subject: Optional[str]
    content: str
    letter_type: str
    image_url: Optional[str]
    status: str
    is_read: bool
    has_voice_note: bool = False
    has_attachments: bool = False
    campaign_id: Optional[UUID]
    parent_letter_id: Optional[UUID]
    created_at: datetime
    delivered_at: Optional[datetime]
    
    # Nested data
    sender: Optional[SenderInfo] = None
    voice_notes: List[VoiceNoteResponse] = []
    media_attachments: List[MediaAttachmentResponse] = []

    class Config:
        from_attributes = True


class LetterPreview(BaseModel):
    """Schema for letter preview in inbox/list views"""
    id: UUID
    sender_id: UUID
    sender_display_name: Optional[str]
    sender_avatar_id: int
    subject: Optional[str]
    preview: str  # First 100 chars of content
    letter_type: str
    status: str
    is_read: bool
    has_voice_note: bool
    has_attachments: bool
    created_at: datetime

    class Config:
        from_attributes = True


class LetterListResponse(BaseModel):
    """Schema for paginated letter list"""
    letters: List[LetterPreview]
    total: int
    page: int
    per_page: int
    unread_count: int = 0


# ============== Voice Note Schemas ==============

class VoiceNoteCreate(BaseModel):
    """Schema for creating a voice note"""
    letter_id: UUID
    duration_seconds: Optional[int] = None


class VoiceNoteModerate(BaseModel):
    """Schema for moderating a voice note"""
    action: str = Field(..., description="Action: approve or reject")
    notes: Optional[str] = None


# ============== Media Attachment Schemas ==============

class MediaAttachmentCreate(BaseModel):
    """Schema for creating a media attachment"""
    letter_id: UUID
    file_type: str = Field(..., description="Type: photo, drawing, document")
    alt_text: Optional[str] = None


class MediaAttachmentModerate(BaseModel):
    """Schema for moderating a media attachment"""
    action: str = Field(..., description="Action: approve or reject")
    notes: Optional[str] = None


# ============== Reply Schemas ==============

class ReplyCreate(BaseModel):
    """Schema for creating a reply to a letter"""
    content: str = Field(..., min_length=1, max_length=5000)
    subject: Optional[str] = Field(None, max_length=255)
    letter_type: str = Field(default="text")
