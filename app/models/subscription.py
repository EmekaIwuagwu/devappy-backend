"""Subscription model"""

import uuid
from datetime import datetime
from sqlalchemy import Column, String, Integer, TIMESTAMP, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.database import Base


class Subscription(Base):
    """Subscription model"""

    __tablename__ = "subscriptions"

    # Primary Key
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    # Foreign Key
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, unique=True)

    # Subscription Details
    plan_type = Column(String(50), nullable=False)  # free, pro, max
    status = Column(String(50), default="active")  # active, cancelled, expired, trial

    # Billing Period
    current_period_start = Column(TIMESTAMP, nullable=True)
    current_period_end = Column(TIMESTAMP, nullable=True)
    next_billing_date = Column(TIMESTAMP, nullable=True)

    # Usage Tracking
    applications_used_this_month = Column(Integer, default=0)
    applications_limit = Column(Integer, nullable=False)

    # Paystack Integration
    paystack_customer_code = Column(String(255), nullable=True)
    paystack_subscription_code = Column(String(255), nullable=True)

    # Trial
    trial_ends_at = Column(TIMESTAMP, nullable=True)

    # Cancellation
    cancelled_at = Column(TIMESTAMP, nullable=True)

    # Timestamps
    created_at = Column(TIMESTAMP, default=datetime.utcnow, nullable=False)
    updated_at = Column(TIMESTAMP, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    user = relationship("User", back_populates="subscriptions")
    billing_history = relationship("BillingHistory", back_populates="subscription", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Subscription {self.plan_type} - {self.status}>"
