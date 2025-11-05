"""API dependencies"""

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from typing import Optional
from app.database import get_db
from app.models.user import User
from app.core.security import decode_token
from app.core.exceptions import AuthenticationException, AuthorizationException
from app.utils.constants import PlanType

security = HTTPBearer()


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
) -> User:
    """
    Dependency to get current authenticated user from JWT token

    Args:
        credentials: HTTP authorization credentials
        db: Database session

    Returns:
        Current user

    Raises:
        AuthenticationException: If token is invalid or user not found
    """
    try:
        # Decode token
        token = credentials.credentials
        payload = decode_token(token)

        # Verify token type
        if payload.get("type") != "access":
            raise AuthenticationException(message="Invalid token type")

        # Get user ID from token
        user_id: str = payload.get("sub")
        if user_id is None:
            raise AuthenticationException(message="Invalid token")

        # Fetch user from database
        user = db.query(User).filter(User.id == user_id).first()

        if user is None:
            raise AuthenticationException(message="User not found")

        if not user.is_active:
            raise AuthenticationException(message="User account is inactive")

        return user

    except AuthenticationException:
        raise
    except Exception as e:
        raise AuthenticationException(message=f"Authentication failed: {str(e)}")


def get_current_active_user(
    current_user: User = Depends(get_current_user)
) -> User:
    """
    Dependency to get current active user

    Args:
        current_user: Current user from get_current_user

    Returns:
        Current active user

    Raises:
        AuthorizationException: If user is not active
    """
    if not current_user.is_active:
        raise AuthorizationException(message="User account is inactive")

    return current_user


def get_current_verified_user(
    current_user: User = Depends(get_current_user)
) -> User:
    """
    Dependency to get current verified user

    Args:
        current_user: Current user from get_current_user

    Returns:
        Current verified user

    Raises:
        AuthorizationException: If email is not verified
    """
    if not current_user.email_verified:
        raise AuthorizationException(message="Email not verified. Please verify your email.")

    return current_user


def require_admin(
    current_user: User = Depends(get_current_user)
) -> User:
    """
    Dependency to require admin user

    Args:
        current_user: Current user from get_current_user

    Returns:
        Current admin user

    Raises:
        AuthorizationException: If user is not admin
    """
    if not current_user.is_admin:
        raise AuthorizationException(message="Admin access required")

    return current_user


def check_subscription_limit(
    current_user: User = Depends(get_current_verified_user),
    db: Session = Depends(get_db)
) -> User:
    """
    Dependency to check if user has reached subscription limit

    Args:
        current_user: Current verified user
        db: Database session

    Returns:
        Current user

    Raises:
        AuthorizationException: If subscription limit is reached
    """
    from app.models.subscription import Subscription
    from app.utils.constants import PLAN_LIMITS

    # Get user's active subscription
    subscription = db.query(Subscription).filter(
        Subscription.user_id == current_user.id,
        Subscription.status == "active"
    ).first()

    if not subscription:
        raise AuthorizationException(message="No active subscription found")

    # Check if limit is reached
    if subscription.applications_used_this_month >= subscription.applications_limit:
        raise AuthorizationException(
            message=f"Application limit reached for {subscription.plan_type} plan. "
                    f"Please upgrade your subscription."
        )

    return current_user
