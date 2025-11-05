"""Application service"""

from sqlalchemy.orm import Session
from sqlalchemy import func, and_, or_
from app.models.application import Application
from app.schemas.application import ApplicationCreate, ApplicationUpdate
from app.core.exceptions import NotFoundException
from typing import List, Optional
from datetime import datetime, timedelta


class ApplicationService:
    """Application service for job application tracking"""

    @staticmethod
    def get_user_applications(
        db: Session,
        user_id: str,
        status: Optional[str] = None,
        platform: Optional[str] = None,
        search: Optional[str] = None,
        skip: int = 0,
        limit: int = 20
    ) -> tuple[List[Application], int]:
        """
        Get user's applications with filters

        Returns:
            Tuple of (applications list, total count)
        """
        query = db.query(Application).filter(Application.user_id == user_id)

        # Apply filters
        if status and status != "all":
            query = query.filter(Application.status == status)

        if platform:
            query = query.filter(Application.job_platform == platform)

        if search:
            search_term = f"%{search}%"
            query = query.filter(
                or_(
                    Application.company_name.ilike(search_term),
                    Application.position_title.ilike(search_term)
                )
            )

        # Get total count
        total = query.count()

        # Get paginated results
        applications = query.order_by(Application.applied_at.desc()).offset(skip).limit(limit).all()

        return applications, total

    @staticmethod
    def get_application_by_id(
        db: Session,
        application_id: str,
        user_id: str
    ) -> Application:
        """Get application by ID"""
        application = db.query(Application).filter(
            Application.id == application_id,
            Application.user_id == user_id
        ).first()

        if not application:
            raise NotFoundException(message="Application not found")

        return application

    @staticmethod
    def create_application(
        db: Session,
        user_id: str,
        application_data: ApplicationCreate
    ) -> Application:
        """Create new application"""
        application = Application(
            user_id=user_id,
            **application_data.model_dump()
        )

        db.add(application)
        db.commit()
        db.refresh(application)

        # Update subscription usage
        from app.models.subscription import Subscription
        subscription = db.query(Subscription).filter(
            Subscription.user_id == user_id,
            Subscription.status == "active"
        ).first()

        if subscription:
            subscription.applications_used_this_month += 1
            db.commit()

        return application

    @staticmethod
    def update_application(
        db: Session,
        application_id: str,
        user_id: str,
        update_data: ApplicationUpdate
    ) -> Application:
        """Update application"""
        application = ApplicationService.get_application_by_id(
            db, application_id, user_id
        )

        update_dict = update_data.model_dump(exclude_unset=True)

        for field, value in update_dict.items():
            setattr(application, field, value)

        # Update status_updated_at if status changed
        if "status" in update_dict:
            application.status_updated_at = datetime.utcnow()

        db.commit()
        db.refresh(application)

        return application

    @staticmethod
    def delete_application(db: Session, application_id: str, user_id: str):
        """Delete application"""
        application = ApplicationService.get_application_by_id(
            db, application_id, user_id
        )

        db.delete(application)
        db.commit()

    @staticmethod
    def get_application_stats(db: Session, user_id: str) -> dict:
        """Get application statistics"""
        # Total applications
        total = db.query(Application).filter(
            Application.user_id == user_id
        ).count()

        # Pending responses (sent or viewed)
        pending = db.query(Application).filter(
            Application.user_id == user_id,
            Application.status.in_(["sent", "viewed"])
        ).count()

        # Interview invites
        interviews = db.query(Application).filter(
            Application.user_id == user_id,
            Application.status == "interview"
        ).count()

        # Accepted
        accepted = db.query(Application).filter(
            Application.user_id == user_id,
            Application.status == "accepted"
        ).count()

        # Success rate
        success_rate = (accepted / total * 100) if total > 0 else 0

        # Get stats from last 30 days for trend calculation
        thirty_days_ago = datetime.utcnow() - timedelta(days=30)
        last_month_total = db.query(Application).filter(
            Application.user_id == user_id,
            Application.applied_at >= thirty_days_ago
        ).count()

        return {
            "total_applications": total,
            "pending_responses": pending,
            "interview_invites": interviews,
            "success_rate": round(success_rate, 1),
            "total_trend": "+12%",  # Placeholder
            "pending_trend": "+8%",  # Placeholder
            "interview_trend": "+2%",  # Placeholder
            "success_trend": "+5%"  # Placeholder
        }

    @staticmethod
    def get_recent_applications(
        db: Session,
        user_id: str,
        limit: int = 5
    ) -> List[Application]:
        """Get recent applications"""
        return db.query(Application).filter(
            Application.user_id == user_id
        ).order_by(Application.applied_at.desc()).limit(limit).all()
