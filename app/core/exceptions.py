"""Custom exception classes"""

from typing import Optional, Any


class CustomException(Exception):
    """Base custom exception class"""

    def __init__(
        self,
        message: str,
        status_code: int = 400,
        error_code: str = "ERROR",
        details: Optional[Any] = None
    ):
        self.message = message
        self.status_code = status_code
        self.error_code = error_code
        self.details = details
        super().__init__(self.message)


class ValidationException(CustomException):
    """Raised when validation fails"""

    def __init__(self, message: str = "Validation error", details: Optional[Any] = None):
        super().__init__(
            message=message,
            status_code=400,
            error_code="VALIDATION_ERROR",
            details=details
        )


class AuthenticationException(CustomException):
    """Raised when authentication fails"""

    def __init__(self, message: str = "Authentication failed"):
        super().__init__(
            message=message,
            status_code=401,
            error_code="AUTHENTICATION_ERROR"
        )


class AuthorizationException(CustomException):
    """Raised when authorization fails"""

    def __init__(self, message: str = "Insufficient permissions"):
        super().__init__(
            message=message,
            status_code=403,
            error_code="AUTHORIZATION_ERROR"
        )


class NotFoundException(CustomException):
    """Raised when resource not found"""

    def __init__(self, message: str = "Resource not found"):
        super().__init__(
            message=message,
            status_code=404,
            error_code="NOT_FOUND"
        )


class ConflictException(CustomException):
    """Raised when there's a conflict (e.g., duplicate email)"""

    def __init__(self, message: str = "Resource already exists"):
        super().__init__(
            message=message,
            status_code=409,
            error_code="CONFLICT"
        )


class RateLimitException(CustomException):
    """Raised when rate limit is exceeded"""

    def __init__(self, message: str = "Rate limit exceeded"):
        super().__init__(
            message=message,
            status_code=429,
            error_code="RATE_LIMIT_EXCEEDED"
        )


class PaymentException(CustomException):
    """Raised when payment processing fails"""

    def __init__(self, message: str = "Payment processing failed", details: Optional[Any] = None):
        super().__init__(
            message=message,
            status_code=402,
            error_code="PAYMENT_ERROR",
            details=details
        )


class SubscriptionException(CustomException):
    """Raised when subscription-related operations fail"""

    def __init__(self, message: str = "Subscription error", details: Optional[Any] = None):
        super().__init__(
            message=message,
            status_code=400,
            error_code="SUBSCRIPTION_ERROR",
            details=details
        )


class FileUploadException(CustomException):
    """Raised when file upload fails"""

    def __init__(self, message: str = "File upload failed", details: Optional[Any] = None):
        super().__init__(
            message=message,
            status_code=400,
            error_code="FILE_UPLOAD_ERROR",
            details=details
        )
