"""
Organizations API routes
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import Optional, List
from uuid import UUID
from datetime import datetime

from app.database import get_db
from app.models.user import User, UserRole
from app.models.organization import Organization, OrganizationType
from app.schemas.organization import (
    OrganizationCreate, OrganizationUpdate, OrganizationResponse,
    OrganizationAdminResponse, OrganizationListResponse, VerifyOrganization
)
from app.middleware.auth import get_current_user, require_admin

router = APIRouter(prefix="/organizations", tags=["Organizations"])


@router.post("/", response_model=OrganizationResponse, status_code=status.HTTP_201_CREATED)
async def create_organization(
    org_data: OrganizationCreate,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    Create a new organization (admin only).
    """
    # Validate type
    try:
        org_type = OrganizationType(org_data.type)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid organization type. Must be: elderly_home or orphanage"
        )
    
    organization = Organization(
        name=org_data.name,
        type=org_type,
        description=org_data.description,
        address=org_data.address,
        city=org_data.city,
        state=org_data.state,
        country=org_data.country,
        postal_code=org_data.postal_code,
        contact_name=org_data.contact_name,
        contact_email=org_data.contact_email,
        contact_phone=org_data.contact_phone,
        participant_count=org_data.participant_count
    )
    
    db.add(organization)
    db.commit()
    db.refresh(organization)
    
    return organization


@router.get("/", response_model=OrganizationListResponse)
async def list_organizations(
    page: int = 1,
    per_page: int = 20,
    type_filter: Optional[str] = None,
    verified_only: bool = False,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    List organizations.
    """
    query = db.query(Organization).filter(Organization.is_active == True)
    
    if type_filter:
        try:
            org_type = OrganizationType(type_filter)
            query = query.filter(Organization.type == org_type)
        except ValueError:
            pass
    
    if verified_only:
        query = query.filter(Organization.verified == True)
    
    total = query.count()
    organizations = query.offset((page - 1) * per_page).limit(per_page).all()
    
    return OrganizationListResponse(
        organizations=organizations,
        total=total,
        page=page,
        per_page=per_page
    )


@router.get("/{org_id}", response_model=OrganizationResponse)
async def get_organization(
    org_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get organization details.
    """
    org = db.query(Organization).filter(Organization.id == org_id).first()
    
    if not org:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Organization not found"
        )
    
    # Return full details for admin, limited for others
    if current_user.role == UserRole.ADMIN:
        return OrganizationAdminResponse.model_validate(org)
    
    return org


@router.put("/{org_id}", response_model=OrganizationResponse)
async def update_organization(
    org_id: UUID,
    org_data: OrganizationUpdate,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    Update organization (admin only).
    """
    org = db.query(Organization).filter(Organization.id == org_id).first()
    
    if not org:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Organization not found"
        )
    
    # Update fields
    update_data = org_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(org, field, value)
    
    org.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(org)
    
    return org


@router.post("/{org_id}/verify")
async def verify_organization(
    org_id: UUID,
    verify_data: VerifyOrganization,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    Verify or unverify an organization (admin only).
    """
    org = db.query(Organization).filter(Organization.id == org_id).first()
    
    if not org:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Organization not found"
        )
    
    org.verified = verify_data.verified
    org.updated_at = datetime.utcnow()
    db.commit()
    
    return {
        "message": f"Organization {'verified' if verify_data.verified else 'unverified'}",
        "organization_id": str(org_id)
    }


@router.get("/{org_id}/members")
async def get_organization_members(
    org_id: UUID,
    page: int = 1,
    per_page: int = 20,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    Get members of an organization (admin only).
    """
    org = db.query(Organization).filter(Organization.id == org_id).first()
    
    if not org:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Organization not found"
        )
    
    query = db.query(User).filter(User.organization_id == org_id)
    total = query.count()
    members = query.offset((page - 1) * per_page).limit(per_page).all()
    
    return {
        "members": [m.to_dict(include_private=True) for m in members],
        "total": total,
        "page": page,
        "per_page": per_page
    }


@router.delete("/{org_id}")
async def deactivate_organization(
    org_id: UUID,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    Deactivate an organization (admin only).
    """
    org = db.query(Organization).filter(Organization.id == org_id).first()
    
    if not org:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Organization not found"
        )
    
    org.is_active = False
    org.updated_at = datetime.utcnow()
    db.commit()
    
    return {"message": "Organization deactivated", "organization_id": str(org_id)}
