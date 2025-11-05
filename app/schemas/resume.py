"""Resume schemas"""

from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from uuid import UUID


class ResumeBase(BaseModel):
    """Base resume schema"""
    filename: str


class ResumeCreate(ResumeBase):
    """Schema for resume creation (handled via file upload)"""
    pass


class ResumeUpdate(BaseModel):
    """Schema for resume update"""
    filename: Optional[str] = None
    is_default: Optional[bool] = None


class ResumeResponse(BaseModel):
    """Schema for resume response"""
    id: UUID
    user_id: UUID
    filename: str
    file_url: str
    file_type: str
    file_size: int
    is_default: bool
    upload_count: int
    uploaded_at: datetime
    last_used_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class ResumeUploadResponse(BaseModel):
    """Schema for resume upload response"""
    success: bool = True
    message: str = "Resume uploaded successfully"
    data: ResumeResponse
