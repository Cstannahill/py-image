from typing import Optional
from app.core.enums import ImageFormat
from app.core.exceptions import (
    ValidationError,
    FileSizeExceededError,
    UnsupportedFormatError,
)
from app.core.config import settings


class ImageValidator:
    """
    Validates image conversion requests and file constraints.

    Implements validation as a distinct concern, separating business rules
    from conversion logic. This adheres to the Single Responsibility Principle
    and makes validation logic easily testable and modifiable.
    """

    @staticmethod
    def validate_file_size(file_size: int) -> None:
        """
        Validate that file size is within acceptable limits.

        Args:
            file_size: Size of uploaded file in bytes

        Raises:
            FileSizeExceededError: If file exceeds maximum allowed size
        """
        if file_size > settings.max_file_size_bytes:
            raise FileSizeExceededError(
                actual_size=file_size, max_size=settings.max_file_size_bytes
            )

    @staticmethod
    def validate_format_combination(
        source_format: ImageFormat, target_format: ImageFormat
    ) -> None:
        """
        Validate that the format combination is supported.

        While converters have their own can_handle checks, this provides
        early validation and clearer error messages to API consumers.

        Args:
            source_format: Source image format
            target_format: Target image format

        Raises:
            ValidationError: If formats are identical (no conversion needed)
        """
        # Normalize JPEG/JPG and TIFF/TIF for comparison
        normalized_source = ImageFormat.normalize_jpeg(
            ImageFormat.normalize_tiff(source_format)
        )
        normalized_target = ImageFormat.normalize_jpeg(
            ImageFormat.normalize_tiff(target_format)
        )

        if normalized_source == normalized_target:
            raise ValidationError(
                f"Source and target formats are identical ({source_format.value}). "
                "No conversion necessary."
            )

    @staticmethod
    def validate_quality_parameter(
        quality: Optional[int], target_format: ImageFormat
    ) -> None:
        """
        Validate quality parameter usage with format.

        Quality only applies to lossy formats. Warn (via exception) if
        quality is specified for lossless formats to prevent user confusion.

        Args:
            quality: Quality value (1-100)
            target_format: Target image format

        Raises:
            ValidationError: If quality specified for lossless format
        """
        if quality is None:
            return

        lossy_formats = {
            ImageFormat.JPEG,
            ImageFormat.JPG,
            ImageFormat.WEBP,
            ImageFormat.AVIF,
        }

        if target_format not in lossy_formats:
            raise ValidationError(
                f"Quality parameter not applicable for {target_format.value} format. "
                f"Quality only applies to lossy formats: {', '.join(f.value for f in lossy_formats)}"
            )

    @staticmethod
    def validate_dimension_constraints(
        width: Optional[int], height: Optional[int]
    ) -> None:
        """
        Validate dimension parameters are reasonable.

        Prevents potential DoS attacks or memory exhaustion from
        extremely large dimension requests.

        Args:
            width: Target width
            height: Target height

        Raises:
            ValidationError: If dimensions are unreasonable
        """
        if width is not None and height is not None:
            total_pixels = width * height
            max_pixels = 100_000_000  # 100 megapixels

            if total_pixels > max_pixels:
                raise ValidationError(
                    f"Requested dimensions ({width}x{height} = {total_pixels:,} pixels) "
                    f"exceed maximum allowed ({max_pixels:,} pixels)"
                )

    @staticmethod
    def validate_svg_parameters(
        source_format: ImageFormat,
        target_format: ImageFormat,
        dpi: Optional[int],
        scale: Optional[float],
    ) -> None:
        """
        Validate SVG-specific parameters are used appropriately.

        DPI and scale parameters only make sense for SVG-to-raster conversions.
        Providing clear validation prevents confusion about parameter effects.

        Args:
            source_format: Source image format
            target_format: Target image format
            dpi: DPI parameter
            scale: Scale parameter

        Raises:
            ValidationError: If SVG parameters used inappropriately
        """
        if dpi is not None or scale is not None:
            if source_format != ImageFormat.SVG:
                raise ValidationError(
                    "DPI and scale parameters only apply when converting FROM SVG format"
                )

            if target_format == ImageFormat.SVG:
                raise ValidationError(
                    "DPI and scale parameters not applicable for SVG-to-SVG conversion"
                )
