"""
Letters API routes - core letter exchange functionality
"""
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.orm import Session
from sqlalchemy import or_
from typing import Optional, List
from uuid import UUID
from datetime import datetime

from app.database import get_db
from app.models.user import User, UserRole
from app.models.letter import Letter, LetterStatus, LetterType, VoiceNote, MediaAttachment
from app.models.audit import AuditLog, AuditActions
from app.schemas.letter import (
    LetterCreate, LetterUpdate, LetterResponse, LetterPreview,
    LetterListResponse, ReplyCreate
)
from app.middleware.auth import get_current_user, require_admin_or_volunteer
from app.utils.security import ContentModerator
from app.config import settings

router = APIRouter(prefix="/letters", tags=["Letters"])


@router.post("/", response_model=LetterResponse, status_code=status.HTTP_201_CREATED)
async def create_letter(
    letter_data: LetterCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Create a new letter (as draft).
    Letters are created as drafts and must be submitted for review.
    """
    # Validate content length
    if len(letter_data.content) > settings.MAX_LETTER_LENGTH:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Letter content exceeds maximum length of {settings.MAX_LETTER_LENGTH} characters"
        )
    
    # Create letter as draft
    letter = Letter(
        sender_id=current_user.id,
        recipient_id=letter_data.recipient_id,
        match_id=letter_data.match_id,
        campaign_id=letter_data.campaign_id,
        parent_letter_id=letter_data.parent_letter_id,
        subject=letter_data.subject,
        content=letter_data.content,
        letter_type=LetterType(letter_data.letter_type),
        image_url=letter_data.image_url,
        status=LetterStatus.DRAFT
    )
    
    db.add(letter)
    db.commit()
    db.refresh(letter)
    
    # Log creation
    audit_log = AuditLog(
        user_id=current_user.id,
        action=AuditActions.LETTER_CREATED,
        entity_type="letter",
        entity_id=letter.id
    )
    db.add(audit_log)
    db.commit()
    
    return letter


@router.get("/inbox", response_model=LetterListResponse)
async def get_inbox(
    page: int = 1,
    per_page: int = 20,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get user's inbox (received letters that have been delivered).
    """
    # Query for delivered letters to this user
    query = db.query(Letter).filter(
        Letter.recipient_id == current_user.id,
        Letter.status == LetterStatus.DELIVERED
    ).order_by(Letter.delivered_at.desc())
    
    # Get total count
    total = query.count()
    
    # Get unread count
    unread_count = query.filter(Letter.is_read == False).count()
    
    # Paginate
    letters = query.offset((page - 1) * per_page).limit(per_page).all()
    
    # Convert to previews
    previews = []
    for letter in letters:
        sender = letter.sender
        previews.append(LetterPreview(
            id=letter.id,
            sender_id=letter.sender_id,
            sender_display_name=sender.display_name if sender else "Unknown",
            sender_avatar_id=sender.avatar_id if sender else 1,
            subject=letter.subject,
            preview=letter.content[:100] + "..." if len(letter.content) > 100 else letter.content,
            letter_type=letter.letter_type.value,
            status=letter.status.value,
            is_read=letter.is_read,
            has_voice_note=len(letter.voice_notes) > 0 if letter.voice_notes else False,
            has_attachments=len(letter.media_attachments) > 0 if letter.media_attachments else False,
            created_at=letter.created_at
        ))
    
    return LetterListResponse(
        letters=previews,
        total=total,
        page=page,
        per_page=per_page,
        unread_count=unread_count
    )


@router.get("/sent", response_model=LetterListResponse)
async def get_sent_letters(
    page: int = 1,
    per_page: int = 20,
    status_filter: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get user's sent letters.
    """
    query = db.query(Letter).filter(
        Letter.sender_id == current_user.id
    ).order_by(Letter.created_at.desc())
    
    # Optional status filter
    if status_filter:
        try:
            status_enum = LetterStatus(status_filter)
            query = query.filter(Letter.status == status_enum)
        except ValueError:
            pass
    
    total = query.count()
    letters = query.offset((page - 1) * per_page).limit(per_page).all()
    
    previews = []
    for letter in letters:
        recipient = letter.recipient
        previews.append(LetterPreview(
            id=letter.id,
            sender_id=letter.sender_id,
            sender_display_name=current_user.display_name or current_user.first_name,
            sender_avatar_id=current_user.avatar_id,
            subject=letter.subject,
            preview=letter.content[:100] + "..." if len(letter.content) > 100 else letter.content,
            letter_type=letter.letter_type.value,
            status=letter.status.value,
            is_read=letter.is_read,
            has_voice_note=len(letter.voice_notes) > 0 if letter.voice_notes else False,
            has_attachments=len(letter.media_attachments) > 0 if letter.media_attachments else False,
            created_at=letter.created_at
        ))
    
    return LetterListResponse(
        letters=previews,
        total=total,
        page=page,
        per_page=per_page,
        unread_count=0
    )


@router.get("/{letter_id}", response_model=LetterResponse)
async def get_letter(
    letter_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get a specific letter.
    Users can only view letters they sent or received.
    """
    letter = db.query(Letter).filter(Letter.id == letter_id).first()
    
    if not letter:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Letter not found"
        )
    
    # Check access (sender, recipient, or admin)
    if (letter.sender_id != current_user.id and 
        letter.recipient_id != current_user.id and
        current_user.role not in [UserRole.ADMIN, UserRole.VOLUNTEER]):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )
    
    # Mark as read if recipient is viewing
    if letter.recipient_id == current_user.id and not letter.is_read:
        letter.is_read = True
        letter.read_at = datetime.utcnow()
        
        audit_log = AuditLog(
            user_id=current_user.id,
            action=AuditActions.LETTER_READ,
            entity_type="letter",
            entity_id=letter.id
        )
        db.add(audit_log)
        db.commit()
    
    return letter


@router.put("/{letter_id}", response_model=LetterResponse)
async def update_letter(
    letter_id: UUID,
    letter_data: LetterUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Update a draft letter.
    Only drafts can be updated.
    """
    letter = db.query(Letter).filter(Letter.id == letter_id).first()
    
    if not letter:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Letter not found"
        )
    
    # Only sender can update
    if letter.sender_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only the sender can update this letter"
        )
    
    # Only drafts can be updated
    if letter.status != LetterStatus.DRAFT:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only draft letters can be updated"
        )
    
    # Update fields
    if letter_data.subject is not None:
        letter.subject = letter_data.subject
    if letter_data.content is not None:
        letter.content = letter_data.content
    if letter_data.image_url is not None:
        letter.image_url = letter_data.image_url
    
    letter.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(letter)
    
    return letter


@router.post("/{letter_id}/submit")
async def submit_letter(
    letter_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Submit a draft letter for moderation review.
    """
    letter = db.query(Letter).filter(Letter.id == letter_id).first()
    
    if not letter:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Letter not found"
        )
    
    if letter.sender_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only the sender can submit this letter"
        )
    
    if letter.status != LetterStatus.DRAFT:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only draft letters can be submitted"
        )
    
    # Check content for potential issues
    moderation_check = ContentModerator.check_content(letter.content)
    
    # Update status to pending review
    letter.status = LetterStatus.PENDING_REVIEW
    letter.updated_at = datetime.utcnow()
    
    # Log submission
    audit_log = AuditLog(
        user_id=current_user.id,
        action=AuditActions.LETTER_SUBMITTED,
        entity_type="letter",
        entity_id=letter.id,
        details={"moderation_flags": moderation_check.get("flags", [])}
    )
    db.add(audit_log)
    db.commit()
    
    return {
        "message": "Letter submitted for review",
        "status": "pending_review",
        "letter_id": str(letter.id)
    }


@router.post("/{letter_id}/reply", response_model=LetterResponse)
async def reply_to_letter(
    letter_id: UUID,
    reply_data: ReplyCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Create a reply to a letter.
    """
    original_letter = db.query(Letter).filter(Letter.id == letter_id).first()
    
    if not original_letter:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Original letter not found"
        )
    
    # Can only reply to letters addressed to you
    if original_letter.recipient_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only reply to letters sent to you"
        )
    
    # Create reply
    reply = Letter(
        sender_id=current_user.id,
        recipient_id=original_letter.sender_id,
        match_id=original_letter.match_id,
        campaign_id=original_letter.campaign_id,
        parent_letter_id=original_letter.id,
        subject=reply_data.subject or f"Re: {original_letter.subject or 'Your letter'}",
        content=reply_data.content,
        letter_type=LetterType(reply_data.letter_type),
        status=LetterStatus.DRAFT
    )
    
    db.add(reply)
    db.commit()
    db.refresh(reply)
    
    return reply


@router.delete("/{letter_id}")
async def delete_letter(
    letter_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Delete a draft letter.
    Only drafts can be deleted.
    """
    letter = db.query(Letter).filter(Letter.id == letter_id).first()
    
    if not letter:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Letter not found"
        )
    
    if letter.sender_id != current_user.id and current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )
    
    if letter.status != LetterStatus.DRAFT and current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only draft letters can be deleted"
        )
    
    db.delete(letter)
    db.commit()
    
    return {"message": "Letter deleted"}
