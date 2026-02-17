"""
Moderation API routes - content approval and safety
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import or_
from typing import Optional
from uuid import UUID
from datetime import datetime
from pydantic import BaseModel

from app.database import get_db
from app.models.user import User, UserRole
from app.models.letter import Letter, LetterStatus, VoiceNote, MediaAttachment, ContentStatus
from app.models.audit import AuditLog, AuditActions
from app.middleware.auth import require_admin_or_volunteer
from app.utils.security import ContentModerator

router = APIRouter(prefix="/moderation", tags=["Moderation"])


class ModerationAction(BaseModel):
    """Schema for moderation action"""
    action: str  # approve or reject
    notes: Optional[str] = None


@router.get("/queue")
async def get_moderation_queue(
    page: int = 1,
    per_page: int = 20,
    content_type: Optional[str] = None,
    current_user: User = Depends(require_admin_or_volunteer),
    db: Session = Depends(get_db)
):
    """
    Get pending content for moderation (admin/volunteer only).
    """
    items = []
    
    # Get pending letters
    if content_type is None or content_type == "letter":
        letters = db.query(Letter).filter(
            Letter.status == LetterStatus.PENDING_REVIEW
        ).order_by(Letter.created_at.asc()).all()
        
        for letter in letters:
            # Check content for flags
            moderation_check = ContentModerator.check_content(letter.content)
            
            items.append({
                "id": str(letter.id),
                "type": "letter",
                "sender_id": str(letter.sender_id),
                "sender_name": letter.sender.display_name if letter.sender else "Unknown",
                "recipient_id": str(letter.recipient_id) if letter.recipient_id else None,
                "content_preview": letter.content[:200] + "..." if len(letter.content) > 200 else letter.content,
                "has_voice_note": len(letter.voice_notes) > 0 if letter.voice_notes else False,
                "has_attachments": len(letter.media_attachments) > 0 if letter.media_attachments else False,
                "created_at": letter.created_at.isoformat(),
                "flags": moderation_check.get("flags", []),
                "requires_attention": len(moderation_check.get("flags", [])) > 0
            })
    
    # Get pending voice notes
    if content_type is None or content_type == "voice_note":
        voice_notes = db.query(VoiceNote).filter(
            VoiceNote.status == ContentStatus.PENDING_REVIEW
        ).order_by(VoiceNote.created_at.asc()).all()
        
        for vn in voice_notes:
            items.append({
                "id": str(vn.id),
                "type": "voice_note",
                "letter_id": str(vn.letter_id),
                "user_id": str(vn.user_id),
                "user_name": vn.user.display_name if vn.user else "Unknown",
                "duration_seconds": vn.duration_seconds,
                "file_url": vn.file_url,
                "transcript": vn.transcript,
                "created_at": vn.created_at.isoformat(),
                "flags": [],
                "requires_attention": False
            })
    
    # Get pending media attachments
    if content_type is None or content_type == "media":
        attachments = db.query(MediaAttachment).filter(
            MediaAttachment.status == ContentStatus.PENDING_REVIEW
        ).order_by(MediaAttachment.created_at.asc()).all()
        
        for att in attachments:
            items.append({
                "id": str(att.id),
                "type": "media_attachment",
                "letter_id": str(att.letter_id),
                "user_id": str(att.user_id),
                "user_name": att.user.display_name if att.user else "Unknown",
                "file_type": att.file_type,
                "file_url": att.file_url,
                "created_at": att.created_at.isoformat(),
                "flags": [],
                "requires_attention": False
            })
    
    # Sort by created_at and apply pagination
    items.sort(key=lambda x: x["created_at"])
    total = len(items)
    paginated = items[(page - 1) * per_page:page * per_page]
    
    return {
        "items": paginated,
        "total": total,
        "page": page,
        "per_page": per_page,
        "pending_count": {
            "letters": db.query(Letter).filter(Letter.status == LetterStatus.PENDING_REVIEW).count(),
            "voice_notes": db.query(VoiceNote).filter(VoiceNote.status == ContentStatus.PENDING_REVIEW).count(),
            "media": db.query(MediaAttachment).filter(MediaAttachment.status == ContentStatus.PENDING_REVIEW).count()
        }
    }


@router.get("/letter/{letter_id}")
async def get_letter_for_moderation(
    letter_id: UUID,
    current_user: User = Depends(require_admin_or_volunteer),
    db: Session = Depends(get_db)
):
    """
    Get full letter details for moderation.
    """
    letter = db.query(Letter).filter(Letter.id == letter_id).first()
    
    if not letter:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Letter not found"
        )
    
    # Get content moderation check
    moderation_check = ContentModerator.check_content(letter.content)
    
    return {
        "letter": letter.to_dict(),
        "sender": letter.sender.to_dict(include_private=True) if letter.sender else None,
        "recipient": letter.recipient.to_dict(include_private=True) if letter.recipient else None,
        "voice_notes": [vn.to_dict() for vn in letter.voice_notes] if letter.voice_notes else [],
        "media_attachments": [ma.to_dict() for ma in letter.media_attachments] if letter.media_attachments else [],
        "moderation": {
            "flags": moderation_check.get("flags", []),
            "requires_attention": len(moderation_check.get("flags", [])) > 0,
            "safe": moderation_check.get("safe", True)
        }
    }


@router.post("/letter/{letter_id}")
async def moderate_letter(
    letter_id: UUID,
    action_data: ModerationAction,
    current_user: User = Depends(require_admin_or_volunteer),
    db: Session = Depends(get_db)
):
    """
    Approve or reject a letter.
    """
    letter = db.query(Letter).filter(Letter.id == letter_id).first()
    
    if not letter:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Letter not found"
        )
    
    if letter.status != LetterStatus.PENDING_REVIEW:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Letter is not pending review"
        )
    
    if action_data.action == "approve":
        letter.status = LetterStatus.DELIVERED
        letter.delivered_at = datetime.utcnow()
        audit_action = AuditActions.LETTER_APPROVED
    elif action_data.action == "reject":
        letter.status = LetterStatus.REJECTED
        audit_action = AuditActions.LETTER_REJECTED
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid action. Must be 'approve' or 'reject'"
        )
    
    letter.moderation_notes = action_data.notes
    letter.moderated_by = current_user.id
    letter.moderated_at = datetime.utcnow()
    
    # Log moderation action
    audit_log = AuditLog(
        user_id=current_user.id,
        action=audit_action,
        entity_type="letter",
        entity_id=letter.id,
        details={
            "action": action_data.action,
            "notes": action_data.notes
        }
    )
    db.add(audit_log)
    db.commit()
    
    return {
        "message": f"Letter {action_data.action}d",
        "letter_id": str(letter_id),
        "status": letter.status.value
    }


@router.post("/voice-note/{voice_note_id}")
async def moderate_voice_note(
    voice_note_id: UUID,
    action_data: ModerationAction,
    current_user: User = Depends(require_admin_or_volunteer),
    db: Session = Depends(get_db)
):
    """
    Approve or reject a voice note.
    """
    voice_note = db.query(VoiceNote).filter(VoiceNote.id == voice_note_id).first()
    
    if not voice_note:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Voice note not found"
        )
    
    if voice_note.status != ContentStatus.PENDING_REVIEW:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Voice note is not pending review"
        )
    
    if action_data.action == "approve":
        voice_note.status = ContentStatus.APPROVED
        audit_action = AuditActions.VOICE_NOTE_APPROVED
    elif action_data.action == "reject":
        voice_note.status = ContentStatus.REJECTED
        audit_action = AuditActions.VOICE_NOTE_REJECTED
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid action"
        )
    
    # Log moderation action
    audit_log = AuditLog(
        user_id=current_user.id,
        action=audit_action,
        entity_type="voice_note",
        entity_id=voice_note.id,
        details={"action": action_data.action, "notes": action_data.notes}
    )
    db.add(audit_log)
    db.commit()
    
    return {
        "message": f"Voice note {action_data.action}d",
        "voice_note_id": str(voice_note_id),
        "status": voice_note.status.value
    }


@router.post("/media/{media_id}")
async def moderate_media(
    media_id: UUID,
    action_data: ModerationAction,
    current_user: User = Depends(require_admin_or_volunteer),
    db: Session = Depends(get_db)
):
    """
    Approve or reject a media attachment.
    """
    media = db.query(MediaAttachment).filter(MediaAttachment.id == media_id).first()
    
    if not media:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Media attachment not found"
        )
    
    if media.status != ContentStatus.PENDING_REVIEW:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Media attachment is not pending review"
        )
    
    if action_data.action == "approve":
        media.status = ContentStatus.APPROVED
    elif action_data.action == "reject":
        media.status = ContentStatus.REJECTED
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid action"
        )
    
    db.commit()
    
    return {
        "message": f"Media attachment {action_data.action}d",
        "media_id": str(media_id),
        "status": media.status.value
    }


@router.get("/stats")
async def get_moderation_stats(
    current_user: User = Depends(require_admin_or_volunteer),
    db: Session = Depends(get_db)
):
    """
    Get moderation statistics.
    """
    from datetime import timedelta
    
    today = datetime.utcnow().date()
    week_ago = today - timedelta(days=7)
    
    stats = {
        "pending": {
            "letters": db.query(Letter).filter(Letter.status == LetterStatus.PENDING_REVIEW).count(),
            "voice_notes": db.query(VoiceNote).filter(VoiceNote.status == ContentStatus.PENDING_REVIEW).count(),
            "media": db.query(MediaAttachment).filter(MediaAttachment.status == ContentStatus.PENDING_REVIEW).count()
        },
        "today": {
            "approved": db.query(Letter).filter(
                Letter.status == LetterStatus.DELIVERED,
                Letter.moderated_at >= today
            ).count(),
            "rejected": db.query(Letter).filter(
                Letter.status == LetterStatus.REJECTED,
                Letter.moderated_at >= today
            ).count()
        },
        "this_week": {
            "approved": db.query(Letter).filter(
                Letter.status == LetterStatus.DELIVERED,
                Letter.moderated_at >= week_ago
            ).count(),
            "rejected": db.query(Letter).filter(
                Letter.status == LetterStatus.REJECTED,
                Letter.moderated_at >= week_ago
            ).count()
        },
        "total": {
            "letters_delivered": db.query(Letter).filter(Letter.status == LetterStatus.DELIVERED).count(),
            "letters_rejected": db.query(Letter).filter(Letter.status == LetterStatus.REJECTED).count()
        }
    }
    
    return stats
