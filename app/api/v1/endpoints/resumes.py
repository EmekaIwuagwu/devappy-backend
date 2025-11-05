"""Resume endpoints"""

from fastapi import APIRouter, Depends, UploadFile, File, status
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.api.deps import get_current_verified_user
from app.models.user import User
from app.schemas.resume import ResumeResponse, ResumeUpdate
from app.schemas.common import SuccessResponse
from app.services.resume_service import ResumeService
from app.services.cloudinary_service import CloudinaryService
from app.core.exceptions import CustomException

router = APIRouter()


@router.get("", response_model=dict)
async def list_resumes(
    current_user: User = Depends(get_current_verified_user),
    db: Session = Depends(get_db)
):
    """
    List all user resumes

    Requires authentication and email verification
    """
    try:
        resumes = ResumeService.get_user_resumes(db, str(current_user.id))

        return {
            "success": True,
            "message": "Resumes retrieved successfully",
            "data": [ResumeResponse.from_orm(resume) for resume in resumes]
        }

    except CustomException:
        raise
    except Exception as e:
        raise CustomException(
            message=f"Failed to retrieve resumes: {str(e)}",
            status_code=500,
            error_code="RESUME_RETRIEVAL_ERROR"
        )


@router.post("/upload", response_model=dict, status_code=status.HTTP_201_CREATED)
async def upload_resume(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_verified_user),
    db: Session = Depends(get_db)
):
    """
    Upload a new resume

    Requires authentication and email verification

    - **file**: Resume file (PDF, DOC, DOCX - max 5MB)

    Accepted formats: PDF, DOC, DOCX
    Maximum size: 5MB
    """
    try:
        # Upload to Cloudinary
        upload_result = await CloudinaryService.upload_resume(file)

        # Create resume record
        resume = ResumeService.create_resume(
            db,
            str(current_user.id),
            upload_result["filename"],
            upload_result["file_url"],
            upload_result["file_type"],
            upload_result["file_size"]
        )

        return {
            "success": True,
            "message": "Resume uploaded successfully",
            "data": ResumeResponse.from_orm(resume)
        }

    except CustomException:
        raise
    except Exception as e:
        raise CustomException(
            message=f"Failed to upload resume: {str(e)}",
            status_code=500,
            error_code="RESUME_UPLOAD_ERROR"
        )


@router.get("/{resume_id}", response_model=dict)
async def get_resume(
    resume_id: str,
    current_user: User = Depends(get_current_verified_user),
    db: Session = Depends(get_db)
):
    """
    Get resume details

    Requires authentication and email verification
    """
    try:
        resume = ResumeService.get_resume_by_id(db, resume_id, str(current_user.id))

        return {
            "success": True,
            "message": "Resume retrieved successfully",
            "data": ResumeResponse.from_orm(resume)
        }

    except CustomException:
        raise
    except Exception as e:
        raise CustomException(
            message=f"Failed to retrieve resume: {str(e)}",
            status_code=500,
            error_code="RESUME_RETRIEVAL_ERROR"
        )


@router.put("/{resume_id}", response_model=dict)
async def update_resume(
    resume_id: str,
    update_data: ResumeUpdate,
    current_user: User = Depends(get_current_verified_user),
    db: Session = Depends(get_db)
):
    """
    Update resume metadata

    Requires authentication and email verification
    """
    try:
        resume = ResumeService.update_resume(
            db, resume_id, str(current_user.id), update_data
        )

        return {
            "success": True,
            "message": "Resume updated successfully",
            "data": ResumeResponse.from_orm(resume)
        }

    except CustomException:
        raise
    except Exception as e:
        raise CustomException(
            message=f"Failed to update resume: {str(e)}",
            status_code=500,
            error_code="RESUME_UPDATE_ERROR"
        )


@router.delete("/{resume_id}", response_model=SuccessResponse)
async def delete_resume(
    resume_id: str,
    current_user: User = Depends(get_current_verified_user),
    db: Session = Depends(get_db)
):
    """
    Delete resume

    Requires authentication and email verification
    """
    try:
        ResumeService.delete_resume(db, resume_id, str(current_user.id))

        return SuccessResponse(
            message="Resume deleted successfully"
        )

    except CustomException:
        raise
    except Exception as e:
        raise CustomException(
            message=f"Failed to delete resume: {str(e)}",
            status_code=500,
            error_code="RESUME_DELETE_ERROR"
        )


@router.post("/{resume_id}/set-default", response_model=dict)
async def set_default_resume(
    resume_id: str,
    current_user: User = Depends(get_current_verified_user),
    db: Session = Depends(get_db)
):
    """
    Set resume as default

    Requires authentication and email verification
    """
    try:
        resume = ResumeService.set_default_resume(db, resume_id, str(current_user.id))

        return {
            "success": True,
            "message": "Default resume updated successfully",
            "data": ResumeResponse.from_orm(resume)
        }

    except CustomException:
        raise
    except Exception as e:
        raise CustomException(
            message=f"Failed to set default resume: {str(e)}",
            status_code=500,
            error_code="RESUME_DEFAULT_ERROR"
        )
