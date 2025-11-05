"""Subscription schemas"""

from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from uuid import UUID
from app.utils.constants import PlanType, SubscriptionStatus


class SubscriptionBase(BaseModel):
    """Base subscription schema"""
    plan_type: str


class SubscriptionCreate(SubscriptionBase):
    """Schema for subscription creation"""
    pass


class SubscriptionResponse(BaseModel):
    """Schema for subscription response"""
    id: UUID
    user_id: UUID
    plan_type: str
    status: str
    current_period_start: Optional[datetime] = None
    current_period_end: Optional[datetime] = None
    next_billing_date: Optional[datetime] = None
    applications_used_this_month: int
    applications_limit: int
    trial_ends_at: Optional[datetime] = None
    cancelled_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class PlanResponse(BaseModel):
    """Schema for plan response"""
    type: str
    name: str
    price: float
    applications_per_month: int
    features: list
    is_current: bool = False


class PaystackInitializeResponse(BaseModel):
    """Schema for Paystack initialization response"""
    success: bool = True
    authorization_url: str
    access_code: str
    reference: str


class PaystackVerifyRequest(BaseModel):
    """Schema for Paystack verify request"""
    reference: str


class BillingHistoryResponse(BaseModel):
    """Schema for billing history response"""
    id: UUID
    amount: float
    currency: str
    status: str
    payment_method: Optional[str] = None
    billing_date: datetime
    invoice_url: Optional[str] = None

    class Config:
        from_attributes = True


class PaymentMethodResponse(BaseModel):
    """Schema for payment method response"""
    id: UUID
    card_type: Optional[str] = None
    last4: Optional[str] = None
    exp_month: Optional[int] = None
    exp_year: Optional[int] = None
    bank: Optional[str] = None
    is_default: bool

    class Config:
        from_attributes = True
