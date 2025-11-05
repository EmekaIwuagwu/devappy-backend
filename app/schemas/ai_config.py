"""AI Configuration schemas"""

from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from uuid import UUID
from app.utils.constants import JobPlatform, ExperienceLevel, ApplicationFrequency


class AIConfigBase(BaseModel):
    """Base AI configuration schema"""
    selected_platforms: List[str] = Field(..., description="List of job platforms to search")


class AIConfigCreate(AIConfigBase):
    """Schema for AI configuration creation"""
    # Primary preferences
    primary_job_title: str = Field(..., min_length=1, max_length=255)
    primary_location: str = Field(..., min_length=1, max_length=255)
    primary_min_salary: Optional[float] = Field(None, ge=0)
    primary_experience_level: Optional[str] = None
    primary_keywords: Optional[str] = None
    primary_resume_id: Optional[UUID] = None

    # Secondary preferences (optional)
    secondary_job_title: Optional[str] = None
    secondary_location: Optional[str] = None
    secondary_min_salary: Optional[float] = Field(None, ge=0)
    secondary_experience_level: Optional[str] = None
    secondary_keywords: Optional[str] = None
    secondary_resume_id: Optional[UUID] = None

    # Application settings
    application_frequency: str = Field(default="daily")
    max_applications_per_day: int = Field(default=10, ge=1, le=50)
    auto_apply_enabled: bool = Field(default=True)
    email_notifications: bool = Field(default=True)

    class Config:
        json_schema_extra = {
            "example": {
                "selected_platforms": ["linkedin", "indeed", "glassdoor"],
                "primary_job_title": "Senior React Developer",
                "primary_location": "Remote, New York",
                "primary_min_salary": 120000,
                "primary_experience_level": "senior",
                "primary_keywords": "React, TypeScript, Node.js, AWS",
                "secondary_job_title": "Full Stack Developer",
                "secondary_location": "Hybrid, San Francisco",
                "secondary_min_salary": 100000,
                "secondary_experience_level": "mid",
                "secondary_keywords": "JavaScript, Python, PostgreSQL",
                "application_frequency": "daily",
                "max_applications_per_day": 10,
                "auto_apply_enabled": True,
                "email_notifications": True
            }
        }


class AIConfigUpdate(BaseModel):
    """Schema for AI configuration update"""
    selected_platforms: Optional[List[str]] = None
    primary_job_title: Optional[str] = None
    primary_location: Optional[str] = None
    primary_min_salary: Optional[float] = None
    primary_experience_level: Optional[str] = None
    primary_keywords: Optional[str] = None
    primary_resume_id: Optional[UUID] = None
    secondary_job_title: Optional[str] = None
    secondary_location: Optional[str] = None
    secondary_min_salary: Optional[float] = None
    secondary_experience_level: Optional[str] = None
    secondary_keywords: Optional[str] = None
    secondary_resume_id: Optional[UUID] = None
    application_frequency: Optional[str] = None
    max_applications_per_day: Optional[int] = Field(None, ge=1, le=50)
    auto_apply_enabled: Optional[bool] = None
    email_notifications: Optional[bool] = None


class AIConfigResponse(BaseModel):
    """Schema for AI configuration response"""
    id: UUID
    user_id: UUID
    selected_platforms: List[str]
    primary_job_title: str
    primary_location: str
    primary_min_salary: Optional[float] = None
    primary_experience_level: Optional[str] = None
    primary_keywords: Optional[str] = None
    primary_resume_id: Optional[UUID] = None
    secondary_job_title: Optional[str] = None
    secondary_location: Optional[str] = None
    secondary_min_salary: Optional[float] = None
    secondary_experience_level: Optional[str] = None
    secondary_keywords: Optional[str] = None
    secondary_resume_id: Optional[UUID] = None
    application_frequency: str
    max_applications_per_day: int
    auto_apply_enabled: bool
    email_notifications: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class PlatformResponse(BaseModel):
    """Schema for job platform response"""
    id: str
    name: str
    is_popular: bool = False
