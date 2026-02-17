"""
Campaigns API routes - festival/event-based letter campaigns
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import Optional
from uuid import UUID
from datetime import datetime, date
from pydantic import BaseModel

from app.database import get_db
from app.models.user import User, UserRole
from app.models.campaign import Campaign
from app.models.letter import Letter
from app.middleware.auth import get_current_user, require_admin

router = APIRouter(prefix="/campaigns", tags=["Campaigns"])


class CampaignCreate(BaseModel):
    """Schema for creating a campaign"""
    name: str
    slug: str
    description: Optional[str] = None
    theme: Optional[str] = None
    theme_color: Optional[str] = "#FF6B6B"
    banner_image_url: Optional[str] = None
    prompt_template: Optional[str] = None
    sample_prompts: Optional[str] = None
    start_date: date
    end_date: date
    is_featured: bool = False


class CampaignUpdate(BaseModel):
    """Schema for updating a campaign"""
    name: Optional[str] = None
    description: Optional[str] = None
    theme: Optional[str] = None
    theme_color: Optional[str] = None
    banner_image_url: Optional[str] = None
    prompt_template: Optional[str] = None
    sample_prompts: Optional[str] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    is_active: Optional[bool] = None
    is_featured: Optional[bool] = None


@router.post("/", status_code=status.HTTP_201_CREATED)
async def create_campaign(
    campaign_data: CampaignCreate,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    Create a new campaign (admin only).
    """
    # Check slug uniqueness
    existing = db.query(Campaign).filter(Campaign.slug == campaign_data.slug).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Campaign slug already exists"
        )
    
    # Validate dates
    if campaign_data.end_date < campaign_data.start_date:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="End date must be after start date"
        )
    
    campaign = Campaign(
        name=campaign_data.name,
        slug=campaign_data.slug,
        description=campaign_data.description,
        theme=campaign_data.theme,
        theme_color=campaign_data.theme_color,
        banner_image_url=campaign_data.banner_image_url,
        prompt_template=campaign_data.prompt_template,
        sample_prompts=campaign_data.sample_prompts,
        start_date=campaign_data.start_date,
        end_date=campaign_data.end_date,
        is_featured=campaign_data.is_featured
    )
    
    db.add(campaign)
    db.commit()
    db.refresh(campaign)
    
    return campaign.to_dict()


@router.get("/")
async def list_campaigns(
    page: int = 1,
    per_page: int = 20,
    active_only: bool = False,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    List all campaigns.
    """
    query = db.query(Campaign)
    
    if active_only:
        today = date.today()
        query = query.filter(
            Campaign.is_active == True,
            Campaign.start_date <= today,
            Campaign.end_date >= today
        )
    
    total = query.count()
    campaigns = query.order_by(Campaign.start_date.desc()).offset((page - 1) * per_page).limit(per_page).all()
    
    return {
        "campaigns": [c.to_dict() for c in campaigns],
        "total": total,
        "page": page,
        "per_page": per_page
    }


@router.get("/active")
async def get_active_campaigns(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get currently active campaigns.
    """
    today = date.today()
    campaigns = db.query(Campaign).filter(
        Campaign.is_active == True,
        Campaign.start_date <= today,
        Campaign.end_date >= today
    ).order_by(Campaign.is_featured.desc(), Campaign.end_date.asc()).all()
    
    return {
        "campaigns": [c.to_dict() for c in campaigns],
        "total": len(campaigns)
    }


@router.get("/featured")
async def get_featured_campaigns(
    db: Session = Depends(get_db)
):
    """
    Get featured campaigns (public endpoint for homepage).
    """
    today = date.today()
    campaigns = db.query(Campaign).filter(
        Campaign.is_active == True,
        Campaign.is_featured == True,
        Campaign.start_date <= today,
        Campaign.end_date >= today
    ).limit(3).all()
    
    return {
        "campaigns": [c.to_dict() for c in campaigns]
    }


@router.get("/{campaign_id}")
async def get_campaign(
    campaign_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get campaign details.
    """
    campaign = db.query(Campaign).filter(Campaign.id == campaign_id).first()
    
    if not campaign:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Campaign not found"
        )
    
    return campaign.to_dict()


@router.get("/slug/{slug}")
async def get_campaign_by_slug(
    slug: str,
    db: Session = Depends(get_db)
):
    """
    Get campaign by slug (public endpoint).
    """
    campaign = db.query(Campaign).filter(Campaign.slug == slug).first()
    
    if not campaign:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Campaign not found"
        )
    
    return campaign.to_dict()


@router.put("/{campaign_id}")
async def update_campaign(
    campaign_id: UUID,
    campaign_data: CampaignUpdate,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    Update a campaign (admin only).
    """
    campaign = db.query(Campaign).filter(Campaign.id == campaign_id).first()
    
    if not campaign:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Campaign not found"
        )
    
    # Update fields
    update_data = campaign_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(campaign, field, value)
    
    campaign.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(campaign)
    
    return campaign.to_dict()


@router.get("/{campaign_id}/stats")
async def get_campaign_stats(
    campaign_id: UUID,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    Get campaign statistics (admin only).
    """
    campaign = db.query(Campaign).filter(Campaign.id == campaign_id).first()
    
    if not campaign:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Campaign not found"
        )
    
    # Get letter counts
    total_letters = db.query(Letter).filter(Letter.campaign_id == campaign_id).count()
    delivered_letters = db.query(Letter).filter(
        Letter.campaign_id == campaign_id,
        Letter.status == "delivered"
    ).count()
    
    # Get unique participants
    from sqlalchemy import func
    unique_senders = db.query(func.count(func.distinct(Letter.sender_id))).filter(
        Letter.campaign_id == campaign_id
    ).scalar()
    
    return {
        "campaign": campaign.to_dict(),
        "stats": {
            "total_letters": total_letters,
            "delivered_letters": delivered_letters,
            "unique_participants": unique_senders,
            "days_remaining": campaign.days_remaining,
            "is_ongoing": campaign.is_ongoing
        }
    }


@router.delete("/{campaign_id}")
async def deactivate_campaign(
    campaign_id: UUID,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    Deactivate a campaign (admin only).
    """
    campaign = db.query(Campaign).filter(Campaign.id == campaign_id).first()
    
    if not campaign:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Campaign not found"
        )
    
    campaign.is_active = False
    campaign.updated_at = datetime.utcnow()
    db.commit()
    
    return {"message": "Campaign deactivated", "campaign_id": str(campaign_id)}
