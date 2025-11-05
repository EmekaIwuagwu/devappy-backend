"""Authentication endpoints"""

from fastapi import APIRouter, Depends, status, Body
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.user import (
    UserCreate,
    UserLogin,
    UserResponse,
    TokenResponse,
    PasswordReset,
    PasswordResetConfirm
)
from app.schemas.common import SuccessResponse
from app.services.auth_service import AuthService
from app.core.exceptions import CustomException

router = APIRouter()


@router.post("/register", response_model=SuccessResponse, status_code=status.HTTP_201_CREATED)
async def register(
    user_data: UserCreate,
    db: Session = Depends(get_db)
):
    """
    Register a new user

    - **email**: Valid email address (required)
    - **full_name**: Full name (required)
    - **password**: Password with min 8 chars, letters + numbers (required)
    - **confirm_password**: Must match password (required)
    - **terms_accepted**: Must be true (required)
    """
    try:
        # Register user
        user = AuthService.register_user(db, user_data)

        # Generate email verification token (to be sent via email service)
        verification_token = AuthService.generate_email_verification_token(user.email)

        # TODO: Send verification email (will be implemented with email service)

        return SuccessResponse(
            message="Registration successful. Please check your email to verify your account.",
            data={
                "user_id": str(user.id),
                "email": user.email,
                "email_verified": user.email_verified
            }
        )

    except CustomException:
        raise
    except Exception as e:
        raise CustomException(
            message=f"Registration failed: {str(e)}",
            status_code=500,
            error_code="REGISTRATION_ERROR"
        )


@router.post("/login", response_model=dict)
async def login(
    login_data: UserLogin,
    db: Session = Depends(get_db)
):
    """
    Login user and get access tokens

    - **email**: User email (required)
    - **password**: User password (required)

    Returns:
    - **access_token**: JWT access token (15 min expiry)
    - **refresh_token**: JWT refresh token (7 days expiry)
    - **token_type**: Bearer
    - **expires_in**: Expiration time in seconds
    - **user**: User information
    """
    try:
        result = AuthService.login_user(db, login_data)

        return {
            "success": True,
            "message": "Login successful",
            "data": {
                "access_token": result["access_token"],
                "refresh_token": result["refresh_token"],
                "token_type": result["token_type"],
                "expires_in": result["expires_in"],
                "user": UserResponse.from_orm(result["user"])
            }
        }

    except CustomException:
        raise
    except Exception as e:
        raise CustomException(
            message=f"Login failed: {str(e)}",
            status_code=500,
            error_code="LOGIN_ERROR"
        )


@router.post("/refresh", response_model=dict)
async def refresh_token(
    refresh_token: str = Body(..., embed=True),
    db: Session = Depends(get_db)
):
    """
    Get new access token using refresh token

    - **refresh_token**: Valid refresh token (required)

    Returns:
    - **access_token**: New JWT access token
    - **token_type**: Bearer
    - **expires_in**: Expiration time in seconds
    """
    try:
        result = AuthService.refresh_access_token(db, refresh_token)

        return {
            "success": True,
            "message": "Token refreshed successfully",
            "data": result
        }

    except CustomException:
        raise
    except Exception as e:
        raise CustomException(
            message=f"Token refresh failed: {str(e)}",
            status_code=500,
            error_code="TOKEN_REFRESH_ERROR"
        )


@router.post("/forgot-password", response_model=SuccessResponse)
async def forgot_password(
    password_reset: PasswordReset,
    db: Session = Depends(get_db)
):
    """
    Request password reset email

    - **email**: User email (required)

    Sends a password reset link to the email if it exists
    """
    try:
        reset_token = AuthService.request_password_reset(db, password_reset.email)

        # TODO: Send reset email (will be implemented with email service)

        return SuccessResponse(
            message="If the email exists, a password reset link has been sent."
        )

    except Exception as e:
        # Always return success to avoid revealing if email exists
        return SuccessResponse(
            message="If the email exists, a password reset link has been sent."
        )


@router.post("/reset-password", response_model=SuccessResponse)
async def reset_password(
    reset_data: PasswordResetConfirm,
    db: Session = Depends(get_db)
):
    """
    Reset password using reset token

    - **token**: Password reset token (required)
    - **new_password**: New password (required)
    - **confirm_password**: Must match new password (required)
    """
    try:
        AuthService.reset_password(
            db,
            reset_data.token,
            reset_data.new_password,
            reset_data.confirm_password
        )

        return SuccessResponse(
            message="Password reset successful. You can now login with your new password."
        )

    except CustomException:
        raise
    except Exception as e:
        raise CustomException(
            message=f"Password reset failed: {str(e)}",
            status_code=500,
            error_code="PASSWORD_RESET_ERROR"
        )


@router.get("/verify-email/{token}", response_model=SuccessResponse)
async def verify_email(
    token: str,
    db: Session = Depends(get_db)
):
    """
    Verify user email address

    - **token**: Email verification token (required)
    """
    try:
        AuthService.verify_email(db, token)

        return SuccessResponse(
            message="Email verified successfully. You can now access all features."
        )

    except CustomException:
        raise
    except Exception as e:
        raise CustomException(
            message=f"Email verification failed: {str(e)}",
            status_code=500,
            error_code="EMAIL_VERIFICATION_ERROR"
        )


@router.post("/logout", response_model=SuccessResponse)
async def logout():
    """
    Logout user (client-side token removal)

    Note: JWT tokens are stateless. Client should remove tokens from storage.
    """
    return SuccessResponse(
        message="Logout successful. Please remove tokens from client storage."
    )
