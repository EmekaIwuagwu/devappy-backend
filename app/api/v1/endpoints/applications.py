"""Application endpoints"""

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session
from typing import Optional
from app.database import get_db
from app.api.deps import get_current_verified_user, check_subscription_limit
from app.models.user import User
from app.schemas.application import (
    ApplicationCreate,
    ApplicationUpdate,
    ApplicationResponse,
    ApplicationStatsResponse
)
from app.schemas.common import SuccessResponse
from app.core.pagination import PaginationParams, PaginatedResponse
from app.services.application_service import ApplicationService
from app.core.exceptions import CustomException

router = APIRouter()


@router.get("", response_model=dict)
async def list_applications(
    status: Optional[str] = Query(None, description="Filter by status"),
    platform: Optional[str] = Query(None, description="Filter by platform"),
    search: Optional[str] = Query(None, description="Search company or position"),
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_verified_user),
    db: Session = Depends(get_db)
):
    """
    List all applications with filters and pagination

    Requires authentication and email verification

    Filters:
    - **status**: Filter by status (sent, viewed, interview, rejected, accepted, all)
    - **platform**: Filter by platform (linkedin, indeed, etc.)
    - **search**: Search in company name or position title
    - **page**: Page number (default: 1)
    - **per_page**: Items per page (default: 20, max: 100)
    """
    try:
        pagination = PaginationParams(page=page, per_page=per_page)

        applications, total = ApplicationService.get_user_applications(
            db,
            str(current_user.id),
            status=status,
            platform=platform,
            search=search,
            skip=pagination.skip,
            limit=pagination.limit
        )

        response_data = [ApplicationResponse.from_orm(app) for app in applications]

        paginated = PaginatedResponse.create(
            data=response_data,
            total=total,
            page=page,
            per_page=per_page
        )

        return paginated.model_dump()

    except CustomException:
        raise
    except Exception as e:
        raise CustomException(
            message=f"Failed to retrieve applications: {str(e)}",
            status_code=500,
            error_code="APPLICATIONS_RETRIEVAL_ERROR"
        )


@router.get("/stats", response_model=dict)
async def get_stats(
    current_user: User = Depends(get_current_verified_user),
    db: Session = Depends(get_db)
):
    """
    Get application statistics

    Requires authentication and email verification
    """
    try:
        stats = ApplicationService.get_application_stats(db, str(current_user.id))

        return {
            "success": True,
            "message": "Statistics retrieved successfully",
            "data": ApplicationStatsResponse(**stats)
        }

    except CustomException:
        raise
    except Exception as e:
        raise CustomException(
            message=f"Failed to retrieve statistics: {str(e)}",
            status_code=500,
            error_code="STATS_RETRIEVAL_ERROR"
        )


@router.get("/{application_id}", response_model=dict)
async def get_application(
    application_id: str,
    current_user: User = Depends(get_current_verified_user),
    db: Session = Depends(get_db)
):
    """
    Get application details

    Requires authentication and email verification
    """
    try:
        application = ApplicationService.get_application_by_id(
            db, application_id, str(current_user.id)
        )

        return {
            "success": True,
            "message": "Application retrieved successfully",
            "data": ApplicationResponse.from_orm(application)
        }

    except CustomException:
        raise
    except Exception as e:
        raise CustomException(
            message=f"Failed to retrieve application: {str(e)}",
            status_code=500,
            error_code="APPLICATION_RETRIEVAL_ERROR"
        )


@router.post("", response_model=dict, status_code=status.HTTP_201_CREATED)
async def create_application(
    application_data: ApplicationCreate,
    current_user: User = Depends(check_subscription_limit),
    db: Session = Depends(get_db)
):
    """
    Create new application manually

    Requires authentication, email verification, and available subscription quota
    """
    try:
        application = ApplicationService.create_application(
            db, str(current_user.id), application_data
        )

        return {
            "success": True,
            "message": "Application created successfully",
            "data": ApplicationResponse.from_orm(application)
        }

    except CustomException:
        raise
    except Exception as e:
        raise CustomException(
            message=f"Failed to create application: {str(e)}",
            status_code=500,
            error_code="APPLICATION_CREATE_ERROR"
        )


@router.put("/{application_id}", response_model=dict)
async def update_application(
    application_id: str,
    update_data: ApplicationUpdate,
    current_user: User = Depends(get_current_verified_user),
    db: Session = Depends(get_db)
):
    """
    Update application

    Requires authentication and email verification
    """
    try:
        application = ApplicationService.update_application(
            db, application_id, str(current_user.id), update_data
        )

        return {
            "success": True,
            "message": "Application updated successfully",
            "data": ApplicationResponse.from_orm(application)
        }

    except CustomException:
        raise
    except Exception as e:
        raise CustomException(
            message=f"Failed to update application: {str(e)}",
            status_code=500,
            error_code="APPLICATION_UPDATE_ERROR"
        )


@router.delete("/{application_id}", response_model=SuccessResponse)
async def delete_application(
    application_id: str,
    current_user: User = Depends(get_current_verified_user),
    db: Session = Depends(get_db)
):
    """
    Delete application

    Requires authentication and email verification
    """
    try:
        ApplicationService.delete_application(
            db, application_id, str(current_user.id)
        )

        return SuccessResponse(
            message="Application deleted successfully"
        )

    except CustomException:
        raise
    except Exception as e:
        raise CustomException(
            message=f"Failed to delete application: {str(e)}",
            status_code=500,
            error_code="APPLICATION_DELETE_ERROR"
        )
