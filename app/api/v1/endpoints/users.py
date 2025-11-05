"""User endpoints"""

from fastapi import APIRouter, Depends, UploadFile, File, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.api.deps import get_current_user, get_current_verified_user
from app.models.user import User
from app.schemas.user import UserResponse, UserUpdate
from app.schemas.common import SuccessResponse
from app.services.user_service import UserService
from app.core.exceptions import CustomException

router = APIRouter()


@router.get("/profile", response_model=dict)
async def get_profile(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get current user profile

    Requires authentication
    """
    try:
        return {
            "success": True,
            "message": "Profile retrieved successfully",
            "data": UserResponse.from_orm(current_user)
        }

    except CustomException:
        raise
    except Exception as e:
        raise CustomException(
            message=f"Failed to retrieve profile: {str(e)}",
            status_code=500,
            error_code="PROFILE_RETRIEVAL_ERROR"
        )


@router.put("/profile", response_model=dict)
async def update_profile(
    profile_data: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Update current user profile

    Requires authentication

    Updatable fields:
    - full_name
    - phone
    - location
    - linkedin_url
    - github_url
    - portfolio_url
    - current_role
    - years_of_experience
    - preferred_job_type
    - salary_expectations
    - professional_bio
    - skills (array of strings)
    """
    try:
        updated_user = UserService.update_user_profile(
            db, str(current_user.id), profile_data
        )

        return {
            "success": True,
            "message": "Profile updated successfully",
            "data": UserResponse.from_orm(updated_user)
        }

    except CustomException:
        raise
    except Exception as e:
        raise CustomException(
            message=f"Failed to update profile: {str(e)}",
            status_code=500,
            error_code="PROFILE_UPDATE_ERROR"
        )


@router.post("/profile/photo", response_model=dict)
async def upload_profile_photo(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Upload user profile photo

    Requires authentication

    - **file**: Image file (JPG, JPEG, PNG, GIF - max 2MB)

    NOTE: Cloudinary service needs to be implemented
    """
    try:
        # TODO: Implement Cloudinary upload
        # For now, return a placeholder
        raise CustomException(
            message="Photo upload feature coming soon",
            status_code=501,
            error_code="NOT_IMPLEMENTED"
        )

        # When implemented:
        # from app.services.cloudinary_service import CloudinaryService
        # photo_url = CloudinaryService.upload_profile_photo(file)
        # updated_user = UserService.update_profile_photo(db, str(current_user.id), photo_url)
        # return UserResponse.from_orm(updated_user)

    except CustomException:
        raise
    except Exception as e:
        raise CustomException(
            message=f"Failed to upload photo: {str(e)}",
            status_code=500,
            error_code="PHOTO_UPLOAD_ERROR"
        )


@router.delete("/profile/photo", response_model=SuccessResponse)
async def delete_profile_photo(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Delete user profile photo

    Requires authentication
    """
    try:
        # TODO: Delete from Cloudinary
        # from app.services.cloudinary_service import CloudinaryService
        # CloudinaryService.delete_photo(current_user.profile_photo_url)

        UserService.delete_profile_photo(db, str(current_user.id))

        return SuccessResponse(
            message="Profile photo deleted successfully"
        )

    except CustomException:
        raise
    except Exception as e:
        raise CustomException(
            message=f"Failed to delete photo: {str(e)}",
            status_code=500,
            error_code="PHOTO_DELETE_ERROR"
        )


@router.get("/account", response_model=dict)
async def get_account_settings(
    current_user: User = Depends(get_current_user)
):
    """
    Get account settings

    Requires authentication
    """
    return {
        "success": True,
        "message": "Account settings retrieved successfully",
        "data": {
            "email": current_user.email,
            "email_verified": current_user.email_verified,
            "is_active": current_user.is_active,
            "oauth_provider": current_user.oauth_provider,
            "created_at": current_user.created_at,
            "last_login": current_user.last_login
        }
    }
