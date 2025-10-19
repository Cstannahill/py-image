from typing import Any, Optional


class ImageAPIException(Exception):
    """Base exception for all image API errors."""

    def __init__(
        self,
        message: str,
        status_code: int = 500,
        details: Optional[dict[str, Any]] = None,
    ):
        self.message = message
        self.status_code = status_code
        self.details = details or {}
        super().__init__(self.message)


class UnsupportedFormatError(ImageAPIException):
    """Raised when an image format is not supported."""

    def __init__(self, format: str, details: Optional[dict[str, Any]] = None):
        super().__init__(
            message=f"Format '{format}' is not supported",
            status_code=400,
            details=details,
        )


class ConversionError(ImageAPIException):
    """Raised when image conversion fails."""

    def __init__(self, message: str, details: Optional[dict[str, Any]] = None):
        super().__init__(
            message=f"Conversion failed: {message}", status_code=422, details=details
        )


class ValidationError(ImageAPIException):
    """Raised when input validation fails."""

    def __init__(self, message: str, details: Optional[dict[str, Any]] = None):
        super().__init__(
            message=f"Validation error: {message}", status_code=400, details=details
        )


class FileSizeExceededError(ImageAPIException):
    """Raised when uploaded file exceeds size limit."""

    def __init__(self, actual_size: int, max_size: int):
        super().__init__(
            message=f"File size ({actual_size} bytes) exceeds maximum allowed size ({max_size} bytes)",
            status_code=413,
            details={"actual_size": actual_size, "max_size": max_size},
        )


class InvalidImageError(ImageAPIException):
    """Raised when image data is corrupted or invalid."""

    def __init__(self, message: str = "Invalid or corrupted image data"):
        super().__init__(message=message, status_code=400)
