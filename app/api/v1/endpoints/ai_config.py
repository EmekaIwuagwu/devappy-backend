"""AI Configuration endpoints"""

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.api.deps import get_current_verified_user
from app.models.user import User
from app.schemas.ai_config import AIConfigCreate, AIConfigUpdate, AIConfigResponse, PlatformResponse
from app.schemas.common import SuccessResponse
from app.services.ai_config_service import AIConfigService
from app.core.exceptions import CustomException
from app.utils.constants import JobPlatform, POPULAR_PLATFORMS

router = APIRouter()


@router.get("", response_model=dict)
async def get_ai_config(
    current_user: User = Depends(get_current_verified_user),
    db: Session = Depends(get_db)
):
    """
    Get user's AI configuration

    Requires authentication and email verification
    """
    try:
        config = AIConfigService.get_user_config(db, str(current_user.id))

        if not config:
            return {
                "success": True,
                "message": "No AI configuration found",
                "data": None
            }

        return {
            "success": True,
            "message": "AI configuration retrieved successfully",
            "data": AIConfigResponse.from_orm(config)
        }

    except CustomException:
        raise
    except Exception as e:
        raise CustomException(
            message=f"Failed to retrieve AI configuration: {str(e)}",
            status_code=500,
            error_code="AI_CONFIG_RETRIEVAL_ERROR"
        )


@router.post("", response_model=dict, status_code=status.HTTP_201_CREATED)
async def create_ai_config(
    config_data: AIConfigCreate,
    current_user: User = Depends(get_current_verified_user),
    db: Session = Depends(get_db)
):
    """
    Create or update AI configuration

    Requires authentication and email verification
    """
    try:
        config = AIConfigService.create_config(
            db, str(current_user.id), config_data
        )

        return {
            "success": True,
            "message": "AI configuration saved successfully",
            "data": AIConfigResponse.from_orm(config)
        }

    except CustomException:
        raise
    except Exception as e:
        raise CustomException(
            message=f"Failed to create AI configuration: {str(e)}",
            status_code=500,
            error_code="AI_CONFIG_CREATE_ERROR"
        )


@router.put("/{config_id}", response_model=dict)
async def update_ai_config(
    config_id: str,
    update_data: AIConfigUpdate,
    current_user: User = Depends(get_current_verified_user),
    db: Session = Depends(get_db)
):
    """
    Update AI configuration

    Requires authentication and email verification
    """
    try:
        config = AIConfigService.update_config(
            db, config_id, str(current_user.id), update_data
        )

        return {
            "success": True,
            "message": "AI configuration updated successfully",
            "data": AIConfigResponse.from_orm(config)
        }

    except CustomException:
        raise
    except Exception as e:
        raise CustomException(
            message=f"Failed to update AI configuration: {str(e)}",
            status_code=500,
            error_code="AI_CONFIG_UPDATE_ERROR"
        )


@router.delete("/{config_id}", response_model=SuccessResponse)
async def delete_ai_config(
    config_id: str,
    current_user: User = Depends(get_current_verified_user),
    db: Session = Depends(get_db)
):
    """
    Delete AI configuration

    Requires authentication and email verification
    """
    try:
        AIConfigService.delete_config(db, config_id, str(current_user.id))

        return SuccessResponse(
            message="AI configuration deleted successfully"
        )

    except CustomException:
        raise
    except Exception as e:
        raise CustomException(
            message=f"Failed to delete AI configuration: {str(e)}",
            status_code=500,
            error_code="AI_CONFIG_DELETE_ERROR"
        )


@router.get("/platforms", response_model=dict)
async def get_platforms():
    """
    Get available job platforms

    No authentication required
    """
    try:
        platforms = []

        for platform in JobPlatform:
            platforms.append(PlatformResponse(
                id=platform.value,
                name=platform.value.replace('_', ' ').title(),
                is_popular=platform in POPULAR_PLATFORMS
            ))

        # Sort: popular first, then alphabetically
        platforms.sort(key=lambda x: (not x.is_popular, x.name))

        return {
            "success": True,
            "message": "Platforms retrieved successfully",
            "data": platforms
        }

    except Exception as e:
        raise CustomException(
            message=f"Failed to retrieve platforms: {str(e)}",
            status_code=500,
            error_code="PLATFORMS_RETRIEVAL_ERROR"
        )
