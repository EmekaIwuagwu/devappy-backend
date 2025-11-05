"""Common schemas"""

from pydantic import BaseModel
from datetime import datetime
from typing import Any, Optional


class SuccessResponse(BaseModel):
    """Standard success response"""
    success: bool = True
    message: str
    data: Optional[Any] = None
    timestamp: datetime = datetime.utcnow()


class ErrorDetail(BaseModel):
    """Error detail"""
    field: Optional[str] = None
    message: str


class ErrorResponse(BaseModel):
    """Standard error response"""
    success: bool = False
    error: dict
    timestamp: datetime = datetime.utcnow()
