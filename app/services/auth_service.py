"""Authentication service"""

from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from app.models.user import User
from app.models.subscription import Subscription
from app.schemas.user import UserCreate, UserLogin
from app.core.security import (
    verify_password,
    get_password_hash,
    create_access_token,
    create_refresh_token,
    create_email_verification_token,
    create_password_reset_token,
    verify_password_reset_token,
    verify_email_token
)
from app.core.exceptions import (
    AuthenticationException,
    ConflictException,
    ValidationException,
    NotFoundException
)
from app.utils.validators import validate_password, validate_password_match
from app.utils.constants import PlanType, PLAN_LIMITS
from app.config import settings


class AuthService:
    """Authentication service"""

    @staticmethod
    def register_user(db: Session, user_data: UserCreate) -> User:
        """
        Register a new user

        Args:
            db: Database session
            user_data: User registration data

        Returns:
            Created user

        Raises:
            ConflictException: If email already exists
            ValidationException: If validation fails
        """
        # Validate password
        validate_password(user_data.password)
        validate_password_match(user_data.password, user_data.confirm_password)

        # Check if terms are accepted
        if not user_data.terms_accepted:
            raise ValidationException(message="You must accept the terms and conditions")

        # Check if email already exists
        existing_user = db.query(User).filter(User.email == user_data.email).first()
        if existing_user:
            raise ConflictException(message="Email already registered")

        # Create user
        hashed_password = get_password_hash(user_data.password)
        new_user = User(
            email=user_data.email,
            full_name=user_data.full_name,
            password_hash=hashed_password,
            email_verified=False,
            is_active=True
        )

        db.add(new_user)
        db.commit()
        db.refresh(new_user)

        # Create free subscription for new user
        AuthService._create_default_subscription(db, new_user.id)

        return new_user

    @staticmethod
    def _create_default_subscription(db: Session, user_id: str):
        """Create default free subscription for new user"""
        subscription = Subscription(
            user_id=user_id,
            plan_type=PlanType.FREE,
            status="active",
            applications_used_this_month=0,
            applications_limit=PLAN_LIMITS[PlanType.FREE]["applications_per_month"],
            current_period_start=datetime.utcnow(),
            current_period_end=datetime.utcnow() + timedelta(days=30)
        )

        db.add(subscription)
        db.commit()

    @staticmethod
    def login_user(db: Session, login_data: UserLogin) -> dict:
        """
        Authenticate user and generate tokens

        Args:
            db: Database session
            login_data: Login credentials

        Returns:
            Dictionary with tokens and user info

        Raises:
            AuthenticationException: If credentials are invalid
        """
        # Find user by email
        user = db.query(User).filter(User.email == login_data.email).first()

        if not user:
            raise AuthenticationException(message="Invalid email or password")

        # Verify password
        if not verify_password(login_data.password, user.password_hash):
            raise AuthenticationException(message="Invalid email or password")

        # Check if user is active
        if not user.is_active:
            raise AuthenticationException(message="Account is inactive")

        # Update last login
        user.last_login = datetime.utcnow()
        db.commit()

        # Generate tokens
        access_token = create_access_token(data={"sub": str(user.id)})
        refresh_token = create_refresh_token(data={"sub": str(user.id)})

        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer",
            "expires_in": settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES * 60,
            "user": user
        }

    @staticmethod
    def refresh_access_token(db: Session, refresh_token: str) -> dict:
        """
        Generate new access token from refresh token

        Args:
            db: Database session
            refresh_token: Refresh token

        Returns:
            Dictionary with new access token

        Raises:
            AuthenticationException: If refresh token is invalid
        """
        from app.core.security import decode_token

        try:
            payload = decode_token(refresh_token)

            # Verify token type
            if payload.get("type") != "refresh":
                raise AuthenticationException(message="Invalid token type")

            user_id = payload.get("sub")
            if not user_id:
                raise AuthenticationException(message="Invalid token")

            # Verify user exists
            user = db.query(User).filter(User.id == user_id).first()
            if not user:
                raise AuthenticationException(message="User not found")

            if not user.is_active:
                raise AuthenticationException(message="Account is inactive")

            # Generate new access token
            access_token = create_access_token(data={"sub": str(user.id)})

            return {
                "access_token": access_token,
                "token_type": "bearer",
                "expires_in": settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES * 60
            }

        except Exception as e:
            raise AuthenticationException(message=f"Invalid refresh token: {str(e)}")

    @staticmethod
    def request_password_reset(db: Session, email: str) -> str:
        """
        Generate password reset token

        Args:
            db: Database session
            email: User email

        Returns:
            Password reset token

        Raises:
            NotFoundException: If user not found
        """
        user = db.query(User).filter(User.email == email).first()
        if not user:
            # Don't reveal if email exists or not
            raise NotFoundException(message="If the email exists, a reset link will be sent")

        # Generate reset token
        reset_token = create_password_reset_token(email)

        return reset_token

    @staticmethod
    def reset_password(db: Session, token: str, new_password: str, confirm_password: str):
        """
        Reset user password

        Args:
            db: Database session
            token: Password reset token
            new_password: New password
            confirm_password: Confirmation password

        Raises:
            ValidationException: If validation fails
            NotFoundException: If user not found
        """
        # Validate password
        validate_password(new_password)
        validate_password_match(new_password, confirm_password)

        # Verify token and get email
        email = verify_password_reset_token(token)

        # Find user
        user = db.query(User).filter(User.email == email).first()
        if not user:
            raise NotFoundException(message="User not found")

        # Update password
        user.password_hash = get_password_hash(new_password)
        db.commit()

    @staticmethod
    def verify_email(db: Session, token: str):
        """
        Verify user email

        Args:
            db: Database session
            token: Email verification token

        Raises:
            NotFoundException: If user not found
        """
        # Verify token and get email
        email = verify_email_token(token)

        # Find user
        user = db.query(User).filter(User.email == email).first()
        if not user:
            raise NotFoundException(message="User not found")

        # Update email verification status
        user.email_verified = True
        db.commit()

    @staticmethod
    def generate_email_verification_token(email: str) -> str:
        """Generate email verification token"""
        return create_email_verification_token(email)
