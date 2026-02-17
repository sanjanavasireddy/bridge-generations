"""
Users API routes
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import Optional, List
from uuid import UUID
from datetime import datetime

from app.database import get_db
from app.models.user import User, UserRole
from app.schemas.user import UserResponse, UserUpdate, UserPublicResponse, UserListResponse
from app.middleware.auth import get_current_user, require_admin

router = APIRouter(prefix="/users", tags=["Users"])


@router.get("/", response_model=UserListResponse)
async def list_users(
    page: int = 1,
    per_page: int = 20,
    role: Optional[str] = None,
    organization_id: Optional[UUID] = None,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    List all users (admin only).
    """
    query = db.query(User)
    
    if role:
        try:
            role_enum = UserRole(role)
            query = query.filter(User.role == role_enum)
        except ValueError:
            pass
    
    if organization_id:
        query = query.filter(User.organization_id == organization_id)
    
    total = query.count()
    users = query.offset((page - 1) * per_page).limit(per_page).all()
    
    return UserListResponse(
        users=users,
        total=total,
        page=page,
        per_page=per_page
    )


@router.get("/me", response_model=UserResponse)
async def get_current_user_profile(
    current_user: User = Depends(get_current_user)
):
    """
    Get current user's profile.
    """
    return current_user


@router.put("/me", response_model=UserResponse)
async def update_current_user(
    user_data: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Update current user's profile.
    """
    # Update fields if provided
    if user_data.first_name is not None:
        current_user.first_name = user_data.first_name
    if user_data.last_name is not None:
        current_user.last_name = user_data.last_name
    if user_data.display_name is not None:
        current_user.display_name = user_data.display_name
    if user_data.avatar_id is not None:
        current_user.avatar_id = user_data.avatar_id
    if user_data.age_range is not None:
        current_user.age_range = user_data.age_range
    if user_data.interests is not None:
        current_user.interests = user_data.interests
    if user_data.languages is not None:
        current_user.languages = user_data.languages
    if user_data.accessibility_preferences is not None:
        current_user.accessibility_preferences = user_data.accessibility_preferences.model_dump()
    
    current_user.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(current_user)
    
    return current_user


@router.put("/me/preferences")
async def update_accessibility_preferences(
    preferences: dict,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Update user's accessibility preferences.
    """
    # Validate preferences
    valid_keys = ["font_size", "high_contrast", "voice_enabled", "text_to_speech", "reduce_motion"]
    for key in preferences.keys():
        if key not in valid_keys:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid preference key: {key}"
            )
    
    # Merge with existing preferences
    existing = current_user.accessibility_preferences or {}
    existing.update(preferences)
    current_user.accessibility_preferences = existing
    
    db.commit()
    db.refresh(current_user)
    
    return {"message": "Preferences updated", "preferences": current_user.accessibility_preferences}


@router.get("/{user_id}/public", response_model=UserPublicResponse)
async def get_user_public_profile(
    user_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get public profile of another user.
    Only returns privacy-safe information.
    """
    user = db.query(User).filter(User.id == user_id).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return UserPublicResponse(
        id=user.id,
        display_name=user.display_name or "Anonymous",
        avatar_id=user.avatar_id,
        age_range=user.age_range,
        interests=user.interests
    )


@router.get("/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: UUID,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    Get full user details (admin only).
    """
    user = db.query(User).filter(User.id == user_id).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return user


@router.put("/{user_id}/deactivate")
async def deactivate_user(
    user_id: UUID,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    Deactivate a user account (admin only).
    """
    user = db.query(User).filter(User.id == user_id).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    user.is_active = False
    user.updated_at = datetime.utcnow()
    db.commit()
    
    return {"message": "User deactivated", "user_id": str(user_id)}


@router.put("/{user_id}/activate")
async def activate_user(
    user_id: UUID,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    Activate a user account (admin only).
    """
    user = db.query(User).filter(User.id == user_id).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    user.is_active = True
    user.updated_at = datetime.utcnow()
    db.commit()
    
    return {"message": "User activated", "user_id": str(user_id)}
