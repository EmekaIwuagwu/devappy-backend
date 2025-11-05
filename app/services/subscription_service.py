"""Subscription service"""

from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from app.models.subscription import Subscription
from app.models.billing import BillingHistory
from app.core.exceptions import NotFoundException, SubscriptionException
from app.utils.constants import PlanType, PLAN_LIMITS, PLAN_PRICING
from typing import Optional
import uuid


class SubscriptionService:
    """Subscription management service"""

    @staticmethod
    def get_user_subscription(db: Session, user_id: str) -> Optional[Subscription]:
        """Get user's active subscription"""
        return db.query(Subscription).filter(
            Subscription.user_id == user_id
        ).first()

    @staticmethod
    def get_available_plans() -> list:
        """Get all available subscription plans"""
        plans = []

        for plan_type in [PlanType.FREE, PlanType.PRO, PlanType.MAX]:
            plan_data = {
                "type": plan_type.value,
                "name": plan_type.value.title(),
                "price": PLAN_PRICING[plan_type],
                "applications_per_month": PLAN_LIMITS[plan_type]["applications_per_month"],
                "features": []
            }

            # Add features based on plan
            limits = PLAN_LIMITS[plan_type]

            plan_data["features"].append(
                f"{limits['applications_per_month']} applications/month"
            )

            if limits.get("ai_features"):
                plan_data["features"].append("AI-powered matching")

            if limits.get("priority_support"):
                plan_data["features"].append("Priority support")

            if limits.get("resume_optimization"):
                plan_data["features"].append("Resume optimization")

            if limits.get("custom_integrations"):
                plan_data["features"].append("Custom integrations")

            if limits.get("personal_coach"):
                plan_data["features"].append("Personal job coach")

            if plan_type == PlanType.FREE:
                plan_data["features"].append("Email support")

            plans.append(plan_data)

        return plans

    @staticmethod
    def upgrade_subscription(
        db: Session,
        user_id: str,
        new_plan: PlanType,
        paystack_reference: str
    ) -> Subscription:
        """
        Upgrade user subscription

        Args:
            db: Database session
            user_id: User ID
            new_plan: New plan type
            paystack_reference: Paystack payment reference

        Returns:
            Updated subscription
        """
        subscription = SubscriptionService.get_user_subscription(db, user_id)

        if not subscription:
            raise NotFoundException(message="No subscription found")

        # Update subscription
        subscription.plan_type = new_plan
        subscription.status = "active"
        subscription.applications_limit = PLAN_LIMITS[new_plan]["applications_per_month"]
        subscription.current_period_start = datetime.utcnow()
        subscription.current_period_end = datetime.utcnow() + timedelta(days=30)
        subscription.next_billing_date = datetime.utcnow() + timedelta(days=30)

        # Create billing record
        billing = BillingHistory(
            user_id=user_id,
            subscription_id=subscription.id,
            amount=PLAN_PRICING[new_plan],
            currency="USD",
            status="paid",
            paystack_reference=paystack_reference,
            billing_date=datetime.utcnow()
        )

        db.add(billing)
        db.commit()
        db.refresh(subscription)

        return subscription

    @staticmethod
    def cancel_subscription(db: Session, user_id: str) -> Subscription:
        """
        Cancel user subscription (downgrade to free at end of period)

        Args:
            db: Database session
            user_id: User ID

        Returns:
            Updated subscription
        """
        subscription = SubscriptionService.get_user_subscription(db, user_id)

        if not subscription:
            raise NotFoundException(message="No subscription found")

        if subscription.plan_type == PlanType.FREE:
            raise SubscriptionException(message="Free plan cannot be cancelled")

        # Mark as cancelled (will revert to free at period end)
        subscription.cancelled_at = datetime.utcnow()
        subscription.status = "cancelled"

        db.commit()
        db.refresh(subscription)

        return subscription

    @staticmethod
    def get_billing_history(db: Session, user_id: str) -> list:
        """Get user's billing history"""
        return db.query(BillingHistory).filter(
            BillingHistory.user_id == user_id
        ).order_by(BillingHistory.billing_date.desc()).all()

    @staticmethod
    def check_and_reset_limits(db: Session):
        """
        Check all subscriptions and reset monthly limits if needed
        This should be run as a cron job
        """
        now = datetime.utcnow()

        subscriptions = db.query(Subscription).filter(
            Subscription.status == "active",
            Subscription.current_period_end <= now
        ).all()

        for subscription in subscriptions:
            # Reset usage
            subscription.applications_used_this_month = 0

            # Update billing period
            subscription.current_period_start = now
            subscription.current_period_end = now + timedelta(days=30)
            subscription.next_billing_date = now + timedelta(days=30)

        db.commit()
