"""Core domain logic, configuration, and shared utilities."""

from .config import settings
from .enums import ImageFormat, ConversionStrategy
from .exceptions import (
    ImageAPIException,
    UnsupportedFormatError,
    ConversionError,
    ValidationError,
    FileSizeExceededError,
    InvalidImageError,
)

__all__ = [
    "settings",
    "ImageFormat",
    "ConversionStrategy",
    "ImageAPIException",
    "UnsupportedFormatError",
    "ConversionError",
    "ValidationError",
    "FileSizeExceededError",
    "InvalidImageError",
]
