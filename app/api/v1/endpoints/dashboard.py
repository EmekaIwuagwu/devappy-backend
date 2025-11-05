"""Dashboard endpoints"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.api.deps import get_current_verified_user
from app.models.user import User
from app.schemas.application import ApplicationResponse
from app.services.application_service import ApplicationService
from app.core.exceptions import CustomException

router = APIRouter()


@router.get("/stats", response_model=dict)
async def get_dashboard_stats(
    current_user: User = Depends(get_current_verified_user),
    db: Session = Depends(get_db)
):
    """
    Get dashboard statistics

    Requires authentication and email verification

    Returns:
    - Total applications count
    - Pending responses count
    - Interview invites count
    - Success rate percentage
    - Trend indicators
    """
    try:
        stats = ApplicationService.get_application_stats(db, str(current_user.id))

        return {
            "success": True,
            "message": "Dashboard statistics retrieved successfully",
            "data": stats
        }

    except CustomException:
        raise
    except Exception as e:
        raise CustomException(
            message=f"Failed to retrieve dashboard statistics: {str(e)}",
            status_code=500,
            error_code="DASHBOARD_STATS_ERROR"
        )


@router.get("/recent-applications", response_model=dict)
async def get_recent_applications(
    current_user: User = Depends(get_current_verified_user),
    db: Session = Depends(get_db)
):
    """
    Get recent applications (last 5)

    Requires authentication and email verification
    """
    try:
        applications = ApplicationService.get_recent_applications(
            db, str(current_user.id), limit=5
        )

        return {
            "success": True,
            "message": "Recent applications retrieved successfully",
            "data": [ApplicationResponse.from_orm(app) for app in applications]
        }

    except CustomException:
        raise
    except Exception as e:
        raise CustomException(
            message=f"Failed to retrieve recent applications: {str(e)}",
            status_code=500,
            error_code="RECENT_APPLICATIONS_ERROR"
        )


@router.get("/analytics", response_model=dict)
async def get_analytics(
    current_user: User = Depends(get_current_verified_user),
    db: Session = Depends(get_db)
):
    """
    Get detailed analytics

    Requires authentication and email verification

    Returns detailed analytics including:
    - Applications by status
    - Applications by platform
    - Applications over time
    - Response rate
    """
    try:
        from app.models.application import Application
        from sqlalchemy import func

        # Get applications by status
        status_counts = db.query(
            Application.status,
            func.count(Application.id).label('count')
        ).filter(
            Application.user_id == current_user.id
        ).group_by(Application.status).all()

        # Get applications by platform
        platform_counts = db.query(
            Application.job_platform,
            func.count(Application.id).label('count')
        ).filter(
            Application.user_id == current_user.id
        ).group_by(Application.job_platform).all()

        return {
            "success": True,
            "message": "Analytics retrieved successfully",
            "data": {
                "by_status": [{"status": s, "count": c} for s, c in status_counts],
                "by_platform": [{"platform": p, "count": c} for p, c in platform_counts]
            }
        }

    except CustomException:
        raise
    except Exception as e:
        raise CustomException(
            message=f"Failed to retrieve analytics: {str(e)}",
            status_code=500,
            error_code="ANALYTICS_ERROR"
        )
