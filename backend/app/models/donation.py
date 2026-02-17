"""
Donation model - supporting the platform and organizations
"""
import uuid
from datetime import datetime
from sqlalchemy import Column, String, Text, Boolean, DateTime, Enum, ForeignKey, Numeric
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
import enum

from app.database import Base


class PaymentStatus(str, enum.Enum):
    """Status of payment"""
    PENDING = "pending"
    COMPLETED = "completed"
    FAILED = "failed"
    REFUNDED = "refunded"


class Donation(Base):
    """
    Donation model for financial support.
    Supports both platform-wide and organization-specific donations.
    """
    __tablename__ = "donations"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    
    # Donor info (can be anonymous)
    donor_name = Column(String(255))
    donor_email = Column(String(255))
    is_anonymous = Column(Boolean, default=False)
    
    # Payment details
    amount = Column(Numeric(10, 2), nullable=False)
    currency = Column(String(3), default="INR")
    payment_status = Column(Enum(PaymentStatus), default=PaymentStatus.PENDING)
    payment_method = Column(String(50))  # e.g., "card", "upi", "bank_transfer"
    
    # External payment reference
    payment_id = Column(String(255))  # From payment gateway
    payment_gateway = Column(String(50))  # e.g., "razorpay", "stripe"
    
    # Optional: specific organization support
    organization_id = Column(UUID(as_uuid=True), ForeignKey("organizations.id"))
    
    # Donor message
    message = Column(Text)
    
    # For tax/receipt purposes
    receipt_sent = Column(Boolean, default=False)
    receipt_email = Column(String(255))
    
    # Recurring donation
    is_recurring = Column(Boolean, default=False)
    recurring_frequency = Column(String(20))  # monthly, quarterly, yearly
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime)
    
    # Relationships
    organization = relationship("Organization")

    def __repr__(self):
        return f"<Donation {self.id} - {self.amount} {self.currency}>"
    
    def to_dict(self, include_private=False):
        """Convert to dictionary for API response"""
        data = {
            "id": str(self.id),
            "amount": float(self.amount),
            "currency": self.currency,
            "payment_status": self.payment_status.value,
            "is_anonymous": self.is_anonymous,
            "message": self.message if not self.is_anonymous else None,
            "organization_id": str(self.organization_id) if self.organization_id else None,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }
        
        if not self.is_anonymous:
            data["donor_name"] = self.donor_name
        
        if include_private:
            data.update({
                "donor_email": self.donor_email,
                "payment_id": self.payment_id,
                "payment_gateway": self.payment_gateway,
                "receipt_sent": self.receipt_sent
            })
        
        return data
