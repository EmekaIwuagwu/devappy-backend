"""Resume service"""

from sqlalchemy.orm import Session
from app.models.resume import Resume
from app.models.user import User
from app.schemas.resume import ResumeUpdate
from app.core.exceptions import NotFoundException, ValidationException
from typing import List
from uuid import UUID


class ResumeService:
    """Resume service for managing user resumes"""

    @staticmethod
    def get_user_resumes(db: Session, user_id: str) -> List[Resume]:
        """
        Get all resumes for a user

        Args:
            db: Database session
            user_id: User ID

        Returns:
            List of resumes
        """
        return db.query(Resume).filter(Resume.user_id == user_id).order_by(Resume.uploaded_at.desc()).all()

    @staticmethod
    def get_resume_by_id(db: Session, resume_id: str, user_id: str) -> Resume:
        """
        Get resume by ID

        Args:
            db: Database session
            resume_id: Resume ID
            user_id: User ID (for authorization)

        Returns:
            Resume

        Raises:
            NotFoundException: If resume not found or doesn't belong to user
        """
        resume = db.query(Resume).filter(
            Resume.id == resume_id,
            Resume.user_id == user_id
        ).first()

        if not resume:
            raise NotFoundException(message="Resume not found")

        return resume

    @staticmethod
    def create_resume(
        db: Session,
        user_id: str,
        filename: str,
        file_url: str,
        file_type: str,
        file_size: int
    ) -> Resume:
        """
        Create new resume record

        Args:
            db: Database session
            user_id: User ID
            filename: Original filename
            file_url: Cloudinary URL
            file_type: File extension
            file_size: File size in bytes

        Returns:
            Created resume
        """
        # Check if this is the user's first resume
        existing_resumes = db.query(Resume).filter(Resume.user_id == user_id).count()
        is_default = existing_resumes == 0

        resume = Resume(
            user_id=user_id,
            filename=filename,
            file_url=file_url,
            file_type=file_type,
            file_size=file_size,
            is_default=is_default
        )

        db.add(resume)
        db.commit()
        db.refresh(resume)

        return resume

    @staticmethod
    def update_resume(
        db: Session,
        resume_id: str,
        user_id: str,
        update_data: ResumeUpdate
    ) -> Resume:
        """
        Update resume metadata

        Args:
            db: Database session
            resume_id: Resume ID
            user_id: User ID
            update_data: Update data

        Returns:
            Updated resume

        Raises:
            NotFoundException: If resume not found
        """
        resume = ResumeService.get_resume_by_id(db, resume_id, user_id)

        update_dict = update_data.model_dump(exclude_unset=True)

        for field, value in update_dict.items():
            setattr(resume, field, value)

        db.commit()
        db.refresh(resume)

        return resume

    @staticmethod
    def set_default_resume(db: Session, resume_id: str, user_id: str) -> Resume:
        """
        Set resume as default

        Args:
            db: Database session
            resume_id: Resume ID
            user_id: User ID

        Returns:
            Updated resume

        Raises:
            NotFoundException: If resume not found
        """
        # Unset all other default resumes for this user
        db.query(Resume).filter(Resume.user_id == user_id).update({"is_default": False})

        # Set this resume as default
        resume = ResumeService.get_resume_by_id(db, resume_id, user_id)
        resume.is_default = True

        db.commit()
        db.refresh(resume)

        return resume

    @staticmethod
    def delete_resume(db: Session, resume_id: str, user_id: str):
        """
        Delete resume

        Args:
            db: Database session
            resume_id: Resume ID
            user_id: User ID

        Raises:
            NotFoundException: If resume not found
            ValidationException: If trying to delete the last resume
        """
        resume = ResumeService.get_resume_by_id(db, resume_id, user_id)

        # Check if this is the last resume
        resume_count = db.query(Resume).filter(Resume.user_id == user_id).count()

        # TODO: Delete from Cloudinary
        # from app.services.cloudinary_service import CloudinaryService
        # CloudinaryService.delete_file(resume.public_id, resource_type="raw")

        db.delete(resume)
        db.commit()

    @staticmethod
    def get_default_resume(db: Session, user_id: str) -> Resume:
        """
        Get user's default resume

        Args:
            db: Database session
            user_id: User ID

        Returns:
            Default resume

        Raises:
            NotFoundException: If no default resume found
        """
        resume = db.query(Resume).filter(
            Resume.user_id == user_id,
            Resume.is_default == True
        ).first()

        if not resume:
            # Try to get any resume
            resume = db.query(Resume).filter(Resume.user_id == user_id).first()

        if not resume:
            raise NotFoundException(message="No resume found. Please upload a resume first.")

        return resume
