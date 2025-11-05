"""Application schemas"""

from pydantic import BaseModel, Field, HttpUrl
from typing import Optional
from datetime import datetime
from uuid import UUID
from app.utils.constants import ApplicationStatus, EmploymentType


class ApplicationBase(BaseModel):
    """Base application schema"""
    company_name: str = Field(..., min_length=1, max_length=255)
    position_title: str = Field(..., min_length=1, max_length=255)
    job_platform: str
    job_url: Optional[str] = None
    location: Optional[str] = None
    salary_range: Optional[str] = None
    employment_type: Optional[str] = None


class ApplicationCreate(ApplicationBase):
    """Schema for application creation"""
    resume_id: Optional[UUID] = None
    cover_letter: Optional[str] = None
    notes: Optional[str] = None

    class Config:
        json_schema_extra = {
            "example": {
                "company_name": "TechCorp Inc.",
                "position_title": "Senior React Developer",
                "job_platform": "linkedin",
                "job_url": "https://linkedin.com/jobs/123456",
                "location": "Remote, New York",
                "salary_range": "$120k - $150k",
                "employment_type": "remote",
                "notes": "Great fit for my skills"
            }
        }


class ApplicationUpdate(BaseModel):
    """Schema for application update"""
    status: Optional[str] = None
    notes: Optional[str] = None


class ApplicationResponse(BaseModel):
    """Schema for application response"""
    id: UUID
    user_id: UUID
    company_name: str
    position_title: str
    job_platform: str
    job_url: Optional[str] = None
    location: Optional[str] = None
    salary_range: Optional[str] = None
    employment_type: Optional[str] = None
    status: str
    resume_id: Optional[UUID] = None
    cover_letter: Optional[str] = None
    notes: Optional[str] = None
    applied_at: datetime
    status_updated_at: datetime
    created_at: datetime

    class Config:
        from_attributes = True


class ApplicationStatsResponse(BaseModel):
    """Schema for application statistics"""
    total_applications: int
    pending_responses: int
    interview_invites: int
    success_rate: float
    total_trend: str = "+0%"
    pending_trend: str = "+0%"
    interview_trend: str = "+0%"
    success_trend: str = "+0%"
