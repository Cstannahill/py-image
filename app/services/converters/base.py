from abc import ABC, abstractmethod
from io import BytesIO
from typing import Optional
from app.core.enums import ImageFormat


class ImageConverter(ABC):
    """
    Abstract base converter implementing the Strategy pattern.

    Each concrete converter handles a specific conversion path (e.g., raster-to-raster,
    vector-to-raster). This abstraction allows the service layer to remain agnostic
    to the underlying conversion mechanics, promoting the Open/Closed Principle.
    """

    @abstractmethod
    def convert(
        self,
        image_data: bytes,
        source_format: ImageFormat,
        target_format: ImageFormat,
        quality: Optional[int] = None,
        width: Optional[int] = None,
        height: Optional[int] = None,
        dpi: Optional[int] = None,
        scale: Optional[float] = None,
    ) -> BytesIO:
        """
        Convert image from source format to target format.

        Args:
            image_data: Raw image bytes
            source_format: Source image format
            target_format: Target image format
            quality: Output quality (1-100) for lossy formats
            width: Target width (maintains aspect if height not specified)
            height: Target height (maintains aspect if width not specified)
            dpi: DPI for vector-to-raster conversion
            scale: Scale factor for vector-to-raster conversion

        Returns:
            BytesIO containing converted image data

        Raises:
            ConversionError: If conversion fails
            UnsupportedFormatError: If format combination is not supported
        """
        pass

    @abstractmethod
    def can_handle(
        self, source_format: ImageFormat, target_format: ImageFormat
    ) -> bool:
        """
        Determine if this converter can handle the given format pair.

        Args:
            source_format: Source image format
            target_format: Target image format

        Returns:
            True if this converter supports the conversion
        """
        pass

    @staticmethod
    def calculate_dimensions(
        original_width: int,
        original_height: int,
        target_width: Optional[int],
        target_height: Optional[int],
    ) -> tuple[int, int]:
        """
        Calculate target dimensions while maintaining aspect ratio.

        If both width and height are specified, use them directly.
        If only one is specified, calculate the other maintaining aspect ratio.
        If neither is specified, return original dimensions.

        Args:
            original_width: Original image width
            original_height: Original image height
            target_width: Desired width (optional)
            target_height: Desired height (optional)

        Returns:
            Tuple of (width, height)
        """
        if target_width and target_height:
            return (target_width, target_height)

        if target_width:
            aspect_ratio = original_height / original_width
            return (target_width, int(target_width * aspect_ratio))

        if target_height:
            aspect_ratio = original_width / original_height
            return (int(target_height * aspect_ratio), target_height)

        return (original_width, original_height)
