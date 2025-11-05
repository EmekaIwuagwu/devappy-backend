"""Validation utility functions"""

import re
from typing import List
from app.core.exceptions import ValidationException


def validate_email(email: str) -> bool:
    """
    Validate email format

    Args:
        email: Email address to validate

    Returns:
        True if valid

    Raises:
        ValidationException: If email is invalid
    """
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    if not re.match(pattern, email):
        raise ValidationException(message="Invalid email format")
    return True


def validate_password(password: str) -> bool:
    """
    Validate password strength
    Requirements:
    - Minimum 8 characters
    - At least one letter
    - At least one number

    Args:
        password: Password to validate

    Returns:
        True if valid

    Raises:
        ValidationException: If password doesn't meet requirements
    """
    if len(password) < 8:
        raise ValidationException(
            message="Password must be at least 8 characters long"
        )

    if not re.search(r'[a-zA-Z]', password):
        raise ValidationException(
            message="Password must contain at least one letter"
        )

    if not re.search(r'[0-9]', password):
        raise ValidationException(
            message="Password must contain at least one number"
        )

    return True


def validate_password_match(password: str, confirm_password: str) -> bool:
    """
    Validate that passwords match

    Args:
        password: Password
        confirm_password: Confirmation password

    Returns:
        True if passwords match

    Raises:
        ValidationException: If passwords don't match
    """
    if password != confirm_password:
        raise ValidationException(message="Passwords do not match")
    return True


def validate_file_type(filename: str, allowed_formats: List[str]) -> bool:
    """
    Validate file type

    Args:
        filename: Name of file
        allowed_formats: List of allowed file extensions

    Returns:
        True if valid

    Raises:
        ValidationException: If file type is not allowed
    """
    extension = filename.split('.')[-1].lower()
    if extension not in allowed_formats:
        raise ValidationException(
            message=f"File type not allowed. Allowed types: {', '.join(allowed_formats)}"
        )
    return True


def validate_file_size(file_size: int, max_size: int) -> bool:
    """
    Validate file size

    Args:
        file_size: Size of file in bytes
        max_size: Maximum allowed size in bytes

    Returns:
        True if valid

    Raises:
        ValidationException: If file is too large
    """
    if file_size > max_size:
        max_size_mb = max_size / (1024 * 1024)
        raise ValidationException(
            message=f"File too large. Maximum size: {max_size_mb:.1f}MB"
        )
    return True
