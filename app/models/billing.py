"""Billing History model"""

import uuid
from datetime import datetime
from sqlalchemy import Column, String, TIMESTAMP, ForeignKey, Numeric
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.database import Base


class BillingHistory(Base):
    """Billing History model"""

    __tablename__ = "billing_history"

    # Primary Key
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    # Foreign Keys
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    subscription_id = Column(UUID(as_uuid=True), ForeignKey("subscriptions.id", ondelete="CASCADE"), nullable=True)

    # Payment Details
    amount = Column(Numeric(12, 2), nullable=False)
    currency = Column(String(10), default="USD")
    status = Column(String(50), default="pending")  # paid, failed, pending, refunded

    # Paystack Integration
    paystack_reference = Column(String(255), unique=True, nullable=True)
    invoice_url = Column(String(500), nullable=True)

    # Payment Method
    payment_method = Column(String(100), nullable=True)  # e.g., "Visa ending in 4242"

    # Timestamps
    billing_date = Column(TIMESTAMP, nullable=False)
    created_at = Column(TIMESTAMP, default=datetime.utcnow, nullable=False)

    # Relationships
    user = relationship("User", back_populates="billing_history")
    subscription = relationship("Subscription", back_populates="billing_history")

    def __repr__(self):
        return f"<BillingHistory ${self.amount} - {self.status}>"
