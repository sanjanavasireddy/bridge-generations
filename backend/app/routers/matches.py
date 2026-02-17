"""
Matches API routes - pairing elderly homes with orphanages
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import Optional
from uuid import UUID
from datetime import datetime
from pydantic import BaseModel

from app.database import get_db
from app.models.user import User, UserRole
from app.models.match import Match, MatchStatus
from app.models.organization import Organization, OrganizationType
from app.models.audit import AuditLog, AuditActions
from app.middleware.auth import get_current_user, require_admin

router = APIRouter(prefix="/matches", tags=["Matches"])


class MatchCreate(BaseModel):
    """Schema for creating a match"""
    elderly_home_id: UUID
    orphanage_id: UUID
    description: Optional[str] = None


class MatchStatusUpdate(BaseModel):
    """Schema for updating match status"""
    status: str
    reason: Optional[str] = None


@router.post("/", status_code=status.HTTP_201_CREATED)
async def create_match(
    match_data: MatchCreate,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    Create a match between an elderly home and orphanage (admin only).
    """
    # Validate elderly home
    elderly_home = db.query(Organization).filter(
        Organization.id == match_data.elderly_home_id,
        Organization.type == OrganizationType.ELDERLY_HOME
    ).first()
    
    if not elderly_home:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Elderly home not found"
        )
    
    # Validate orphanage
    orphanage = db.query(Organization).filter(
        Organization.id == match_data.orphanage_id,
        Organization.type == OrganizationType.ORPHANAGE
    ).first()
    
    if not orphanage:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Orphanage not found"
        )
    
    # Check for existing active match
    existing = db.query(Match).filter(
        Match.elderly_home_id == match_data.elderly_home_id,
        Match.orphanage_id == match_data.orphanage_id,
        Match.status.in_([MatchStatus.PENDING, MatchStatus.ACTIVE])
    ).first()
    
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="An active match already exists between these organizations"
        )
    
    # Create match
    match = Match(
        elderly_home_id=match_data.elderly_home_id,
        orphanage_id=match_data.orphanage_id,
        description=match_data.description,
        status=MatchStatus.PENDING,
        created_by=current_user.id
    )
    
    db.add(match)
    db.commit()
    db.refresh(match)
    
    # Log creation
    audit_log = AuditLog(
        user_id=current_user.id,
        action=AuditActions.MATCH_CREATED,
        entity_type="match",
        entity_id=match.id
    )
    db.add(audit_log)
    db.commit()
    
    return match.to_dict()


@router.get("/")
async def list_matches(
    page: int = 1,
    per_page: int = 20,
    status_filter: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    List matches.
    """
    query = db.query(Match)
    
    # Non-admins only see matches involving their organization
    if current_user.role not in [UserRole.ADMIN, UserRole.VOLUNTEER]:
        if current_user.organization_id:
            query = query.filter(
                (Match.elderly_home_id == current_user.organization_id) |
                (Match.orphanage_id == current_user.organization_id)
            )
        else:
            return {"matches": [], "total": 0, "page": page, "per_page": per_page}
    
    if status_filter:
        try:
            status_enum = MatchStatus(status_filter)
            query = query.filter(Match.status == status_enum)
        except ValueError:
            pass
    
    total = query.count()
    matches = query.order_by(Match.created_at.desc()).offset((page - 1) * per_page).limit(per_page).all()
    
    return {
        "matches": [m.to_dict() for m in matches],
        "total": total,
        "page": page,
        "per_page": per_page
    }


@router.get("/{match_id}")
async def get_match(
    match_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get match details.
    """
    match = db.query(Match).filter(Match.id == match_id).first()
    
    if not match:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Match not found"
        )
    
    # Check access
    if current_user.role not in [UserRole.ADMIN, UserRole.VOLUNTEER]:
        if current_user.organization_id not in [match.elderly_home_id, match.orphanage_id]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )
    
    return match.to_dict()


@router.put("/{match_id}/status")
async def update_match_status(
    match_id: UUID,
    status_data: MatchStatusUpdate,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    Update match status (admin only).
    """
    match = db.query(Match).filter(Match.id == match_id).first()
    
    if not match:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Match not found"
        )
    
    # Validate status
    try:
        new_status = MatchStatus(status_data.status)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid status. Must be one of: {[s.value for s in MatchStatus]}"
        )
    
    old_status = match.status
    match.status = new_status
    match.status_reason = status_data.reason
    match.status_changed_at = datetime.utcnow()
    
    if new_status == MatchStatus.ACTIVE:
        match.approved_by = current_user.id
        match.approved_at = datetime.utcnow()
        action = AuditActions.MATCH_APPROVED
    elif new_status == MatchStatus.PAUSED:
        action = AuditActions.MATCH_PAUSED
    elif new_status == MatchStatus.ENDED:
        match.ended_at = datetime.utcnow()
        action = AuditActions.MATCH_ENDED
    else:
        action = "match.status_updated"
    
    # Log status change
    audit_log = AuditLog(
        user_id=current_user.id,
        action=action,
        entity_type="match",
        entity_id=match.id,
        details={
            "old_status": old_status.value,
            "new_status": new_status.value,
            "reason": status_data.reason
        }
    )
    db.add(audit_log)
    db.commit()
    
    return {
        "message": f"Match status updated to {new_status.value}",
        "match_id": str(match_id),
        "status": new_status.value
    }


@router.get("/{match_id}/participants")
async def get_match_participants(
    match_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get participants in a match (members of both organizations).
    Returns privacy-safe public profiles only.
    """
    match = db.query(Match).filter(Match.id == match_id).first()
    
    if not match:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Match not found"
        )
    
    # Check access
    if current_user.role not in [UserRole.ADMIN, UserRole.VOLUNTEER]:
        if current_user.organization_id not in [match.elderly_home_id, match.orphanage_id]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )
    
    # Get elderly participants
    elderly = db.query(User).filter(
        User.organization_id == match.elderly_home_id,
        User.role == UserRole.ELDERLY,
        User.is_active == True,
        User.consent_given == True
    ).all()
    
    # Get child participants
    children = db.query(User).filter(
        User.organization_id == match.orphanage_id,
        User.role == UserRole.CHILD,
        User.is_active == True,
        User.consent_given == True,
        User.guardian_consent == True
    ).all()
    
    return {
        "elderly_participants": [e.to_public_dict() for e in elderly],
        "child_participants": [c.to_public_dict() for c in children],
        "elderly_home": match.elderly_home.to_dict() if match.elderly_home else None,
        "orphanage": match.orphanage.to_dict() if match.orphanage else None
    }
