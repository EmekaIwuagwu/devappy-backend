"""Subscription endpoints"""

from fastapi import APIRouter, Depends, Request, Header, status
from sqlalchemy.orm import Session
from typing import Optional
from app.database import get_db
from app.api.deps import get_current_verified_user
from app.models.user import User
from app.schemas.subscription import (
    SubscriptionResponse,
    PlanResponse,
    PaystackInitializeResponse,
    PaystackVerifyRequest,
    BillingHistoryResponse
)
from app.schemas.common import SuccessResponse
from app.services.subscription_service import SubscriptionService
from app.services.paystack_service import PaystackService
from app.core.exceptions import CustomException
from app.utils.constants import PlanType, PLAN_PRICING
from app.config import settings
import uuid

router = APIRouter()


@router.get("/plans", response_model=dict)
async def get_plans(
    current_user: User = Depends(get_current_verified_user),
    db: Session = Depends(get_db)
):
    """
    Get available subscription plans

    Requires authentication and email verification
    """
    try:
        plans = SubscriptionService.get_available_plans()

        # Mark current plan
        user_subscription = SubscriptionService.get_user_subscription(
            db, str(current_user.id)
        )

        if user_subscription:
            for plan in plans:
                if plan["type"] == user_subscription.plan_type:
                    plan["is_current"] = True

        return {
            "success": True,
            "message": "Plans retrieved successfully",
            "data": plans
        }

    except CustomException:
        raise
    except Exception as e:
        raise CustomException(
            message=f"Failed to retrieve plans: {str(e)}",
            status_code=500,
            error_code="PLANS_RETRIEVAL_ERROR"
        )


@router.get("/current", response_model=dict)
async def get_current_subscription(
    current_user: User = Depends(get_current_verified_user),
    db: Session = Depends(get_db)
):
    """
    Get user's current subscription

    Requires authentication and email verification
    """
    try:
        subscription = SubscriptionService.get_user_subscription(
            db, str(current_user.id)
        )

        if not subscription:
            return {
                "success": True,
                "message": "No subscription found",
                "data": None
            }

        return {
            "success": True,
            "message": "Subscription retrieved successfully",
            "data": SubscriptionResponse.from_orm(subscription)
        }

    except CustomException:
        raise
    except Exception as e:
        raise CustomException(
            message=f"Failed to retrieve subscription: {str(e)}",
            status_code=500,
            error_code="SUBSCRIPTION_RETRIEVAL_ERROR"
        )


@router.post("/initialize", response_model=dict)
async def initialize_payment(
    plan: str,
    current_user: User = Depends(get_current_verified_user),
    db: Session = Depends(get_db)
):
    """
    Initialize Paystack payment for subscription

    Requires authentication and email verification

    Args:
        plan: Plan type (pro or max)
    """
    try:
        # Validate plan
        if plan not in [PlanType.PRO.value, PlanType.MAX.value]:
            raise CustomException(
                message="Invalid plan type. Choose 'pro' or 'max'",
                error_code="INVALID_PLAN"
            )

        plan_type = PlanType(plan)
        amount = PLAN_PRICING[plan_type]

        # Convert to kobo (Paystack uses kobo for NGN)
        # For simplicity, assuming 1 USD = 1000 NGN
        amount_in_kobo = int(amount * 1000 * 100)

        # Generate reference
        reference = f"SUB-{uuid.uuid4().hex[:12].upper()}"

        # Initialize Paystack transaction
        result = PaystackService.initialize_transaction(
            email=current_user.email,
            amount=amount_in_kobo,
            reference=reference,
            callback_url=f"{settings.FRONTEND_URL}/subscription/verify"
        )

        return {
            "success": True,
            "message": "Payment initialized successfully",
            "data": {
                "authorization_url": result["authorization_url"],
                "access_code": result["access_code"],
                "reference": result["reference"]
            }
        }

    except CustomException:
        raise
    except Exception as e:
        raise CustomException(
            message=f"Failed to initialize payment: {str(e)}",
            status_code=500,
            error_code="PAYMENT_INITIALIZATION_ERROR"
        )


@router.post("/verify", response_model=dict)
async def verify_payment(
    verify_data: PaystackVerifyRequest,
    current_user: User = Depends(get_current_verified_user),
    db: Session = Depends(get_db)
):
    """
    Verify Paystack payment and upgrade subscription

    Requires authentication and email verification
    """
    try:
        # Verify transaction with Paystack
        transaction = PaystackService.verify_transaction(verify_data.reference)

        if transaction["status"] != "success":
            raise CustomException(
                message="Payment verification failed",
                error_code="PAYMENT_VERIFICATION_FAILED"
            )

        # Determine plan from amount (simplified)
        amount = transaction["amount"] / 100 / 1000  # Convert from kobo to USD

        if amount >= PLAN_PRICING[PlanType.MAX]:
            new_plan = PlanType.MAX
        elif amount >= PLAN_PRICING[PlanType.PRO]:
            new_plan = PlanType.PRO
        else:
            raise CustomException(
                message="Invalid payment amount",
                error_code="INVALID_AMOUNT"
            )

        # Upgrade subscription
        subscription = SubscriptionService.upgrade_subscription(
            db,
            str(current_user.id),
            new_plan,
            verify_data.reference
        )

        return {
            "success": True,
            "message": "Payment verified and subscription upgraded successfully",
            "data": SubscriptionResponse.from_orm(subscription)
        }

    except CustomException:
        raise
    except Exception as e:
        raise CustomException(
            message=f"Failed to verify payment: {str(e)}",
            status_code=500,
            error_code="PAYMENT_VERIFICATION_ERROR"
        )


@router.post("/cancel", response_model=dict)
async def cancel_subscription(
    current_user: User = Depends(get_current_verified_user),
    db: Session = Depends(get_db)
):
    """
    Cancel subscription (will downgrade to free at end of billing period)

    Requires authentication and email verification
    """
    try:
        subscription = SubscriptionService.cancel_subscription(
            db, str(current_user.id)
        )

        return {
            "success": True,
            "message": "Subscription cancelled. You will be downgraded to free plan at the end of your billing period.",
            "data": SubscriptionResponse.from_orm(subscription)
        }

    except CustomException:
        raise
    except Exception as e:
        raise CustomException(
            message=f"Failed to cancel subscription: {str(e)}",
            status_code=500,
            error_code="SUBSCRIPTION_CANCEL_ERROR"
        )


@router.get("/billing-history", response_model=dict)
async def get_billing_history(
    current_user: User = Depends(get_current_verified_user),
    db: Session = Depends(get_db)
):
    """
    Get billing history

    Requires authentication and email verification
    """
    try:
        history = SubscriptionService.get_billing_history(db, str(current_user.id))

        return {
            "success": True,
            "message": "Billing history retrieved successfully",
            "data": [BillingHistoryResponse.from_orm(h) for h in history]
        }

    except CustomException:
        raise
    except Exception as e:
        raise CustomException(
            message=f"Failed to retrieve billing history: {str(e)}",
            status_code=500,
            error_code="BILLING_HISTORY_ERROR"
        )


@router.post("/webhook", status_code=status.HTTP_200_OK)
async def paystack_webhook(
    request: Request,
    x_paystack_signature: Optional[str] = Header(None),
    db: Session = Depends(get_db)
):
    """
    Paystack webhook endpoint

    Handles webhook events from Paystack
    """
    try:
        # Get raw body
        body = await request.body()

        # Verify signature
        if not PaystackService.verify_webhook_signature(
            body.decode('utf-8'),
            x_paystack_signature
        ):
            raise CustomException(
                message="Invalid webhook signature",
                status_code=401,
                error_code="INVALID_SIGNATURE"
            )

        # Parse event
        import json
        event_data = json.loads(body)

        event_type = event_data.get("event")

        # Handle different event types
        if event_type == "charge.success":
            # Payment successful - handled via verify endpoint
            pass
        elif event_type == "subscription.disable":
            # Subscription disabled
            pass
        elif event_type == "invoice.payment_failed":
            # Payment failed
            pass

        return {"status": "success"}

    except Exception as e:
        # Log error but return 200 to prevent Paystack retries
        print(f"Webhook error: {str(e)}")
        return {"status": "error", "message": str(e)}
