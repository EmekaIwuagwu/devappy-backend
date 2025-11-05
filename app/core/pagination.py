"""Pagination utilities"""

from typing import Generic, TypeVar, List, Optional
from pydantic import BaseModel
from math import ceil

T = TypeVar('T')


class PaginationParams(BaseModel):
    """Pagination parameters"""
    page: int = 1
    per_page: int = 20

    @property
    def skip(self) -> int:
        """Calculate number of records to skip"""
        return (self.page - 1) * self.per_page

    @property
    def limit(self) -> int:
        """Get limit value"""
        return self.per_page


class PaginationMeta(BaseModel):
    """Pagination metadata"""
    page: int
    per_page: int
    total: int
    total_pages: int
    has_next: bool
    has_prev: bool


class PaginatedResponse(BaseModel, Generic[T]):
    """Paginated response wrapper"""
    success: bool = True
    data: List[T]
    pagination: PaginationMeta

    @classmethod
    def create(
        cls,
        data: List[T],
        total: int,
        page: int,
        per_page: int
    ) -> "PaginatedResponse[T]":
        """
        Create a paginated response

        Args:
            data: List of items for current page
            total: Total number of items
            page: Current page number
            per_page: Items per page

        Returns:
            PaginatedResponse instance
        """
        total_pages = ceil(total / per_page) if per_page > 0 else 0

        pagination = PaginationMeta(
            page=page,
            per_page=per_page,
            total=total,
            total_pages=total_pages,
            has_next=page < total_pages,
            has_prev=page > 1
        )

        return cls(
            success=True,
            data=data,
            pagination=pagination
        )
