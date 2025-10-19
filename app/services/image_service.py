from io import BytesIO
from typing import Optional
from app.core.enums import ImageFormat
from app.core.exceptions import UnsupportedFormatError
from app.services.converters.base import ImageConverter
from app.services.converters.raster_converter import RasterConverter
from app.services.converters.svg_converter import SVGConverter
from app.services.validators import ImageValidator


class ImageService:
    """
    Orchestrates image conversion operations through a facade pattern.

    This service layer provides a clean, stable API to the route handlers while
    coordinating multiple converters, validators, and business logic. It embodies
    the Facade pattern, simplifying complex subsystem interactions into a coherent
    interface.

    Responsibilities:
    - Validate conversion requests
    - Route to appropriate converter based on format pair
    - Coordinate cross-cutting concerns (logging, metrics, etc.)
    - Maintain converter registry for extensibility

    Design Notes:
    - Converters are registered at initialization, enabling easy extension
    - Validation occurs before conversion to fail fast
    - Format detection/normalization happens transparently
    """

    def __init__(self):
        """Initialize service with registered converters."""
        self._converters: list[ImageConverter] = [RasterConverter(), SVGConverter()]
        self._validator = ImageValidator()

    def convert_image(
        self,
        image_data: bytes,
        source_format: ImageFormat,
        target_format: ImageFormat,
        quality: Optional[int] = None,
        width: Optional[int] = None,
        height: Optional[int] = None,
        dpi: Optional[int] = None,
        scale: Optional[float] = None,
    ) -> tuple[BytesIO, str]:
        """
        Convert image from source format to target format.

        This is the primary entry point for conversion operations. It orchestrates
        validation, converter selection, and conversion execution while maintaining
        clean separation of concerns.

        Args:
            image_data: Raw image bytes
            source_format: Source image format
            target_format: Target image format
            quality: Output quality (1-100) for lossy formats
            width: Target width in pixels
            height: Target height in pixels
            dpi: DPI for vector-to-raster conversion
            scale: Scale factor for vector-to-raster conversion

        Returns:
            Tuple of (converted image BytesIO, output filename)

        Raises:
            ValidationError: If request parameters are invalid
            UnsupportedFormatError: If format combination not supported
            ConversionError: If conversion fails
        """
        # Comprehensive validation before processing
        self._validate_request(
            file_size=len(image_data),
            source_format=source_format,
            target_format=target_format,
            quality=quality,
            width=width,
            height=height,
            dpi=dpi,
            scale=scale,
        )

        # Select appropriate converter using strategy pattern
        converter = self._select_converter(source_format, target_format)

        # Execute conversion
        converted_data = converter.convert(
            image_data=image_data,
            source_format=source_format,
            target_format=target_format,
            quality=quality,
            width=width,
            height=height,
            dpi=dpi,
            scale=scale,
        )

        # Generate output filename
        output_filename = self._generate_filename(target_format)

        return converted_data, output_filename

    def _validate_request(
        self,
        file_size: int,
        source_format: ImageFormat,
        target_format: ImageFormat,
        quality: Optional[int],
        width: Optional[int],
        height: Optional[int],
        dpi: Optional[int],
        scale: Optional[float],
    ) -> None:
        """
        Execute all validation checks.

        Aggregates validation logic to provide comprehensive, early validation.
        This prevents wasted processing on invalid requests and provides clear
        error messages to API consumers.
        """
        self._validator.validate_file_size(file_size)
        self._validator.validate_format_combination(source_format, target_format)
        self._validator.validate_quality_parameter(quality, target_format)
        self._validator.validate_dimension_constraints(width, height)
        self._validator.validate_svg_parameters(
            source_format, target_format, dpi, scale
        )

    def _select_converter(
        self, source_format: ImageFormat, target_format: ImageFormat
    ) -> ImageConverter:
        """
        Select appropriate converter using chain of responsibility pattern.

        Iterates through registered converters to find one that can handle
        the requested format pair. This design allows for easy extension:
        new converters can be added without modifying existing code.

        Args:
            source_format: Source image format
            target_format: Target image format

        Returns:
            ImageConverter instance capable of handling the conversion

        Raises:
            UnsupportedFormatError: If no converter can handle the format pair
        """
        for converter in self._converters:
            if converter.can_handle(source_format, target_format):
                return converter

        raise UnsupportedFormatError(
            format=f"{source_format.value} → {target_format.value}",
            details={
                "source": source_format.value,
                "target": target_format.value,
                "message": "No converter available for this format combination",
            },
        )

    def _generate_filename(self, format: ImageFormat) -> str:
        """
        Generate appropriate filename for converted image.

        Uses format-normalized extensions to ensure consistency
        (e.g., always "jpeg" not "jpg").

        Args:
            format: Target image format

        Returns:
            Filename with appropriate extension
        """
        # Normalize to canonical extensions
        normalized = ImageFormat.normalize_jpeg(ImageFormat.normalize_tiff(format))
        return f"converted.{normalized.value}"

    def detect_format(
        self, image_data: bytes, filename: Optional[str] = None
    ) -> ImageFormat:
        """
        Detect image format from file data or filename.

        Provides a robust mechanism for format detection that can be used
        by routes when format is not explicitly specified. Uses magic bytes
        for reliable detection, falling back to filename extension.

        Args:
            image_data: Raw image bytes
            filename: Optional filename for extension-based detection

        Returns:
            Detected ImageFormat

        Raises:
            UnsupportedFormatError: If format cannot be detected
        """
        from PIL import Image

        try:
            # Attempt to detect via Pillow (reads magic bytes)
            img = Image.open(BytesIO(image_data))
            format_str = img.format.lower() if img.format else None

            # Map Pillow format names to our enum
            format_map = {
                "png": ImageFormat.PNG,
                "jpeg": ImageFormat.JPEG,
                "webp": ImageFormat.WEBP,
                "tiff": ImageFormat.TIFF,
                "bmp": ImageFormat.BMP,
                "ico": ImageFormat.ICO,
                "heif": ImageFormat.HEIC,
                "avif": ImageFormat.AVIF,
            }

            if format_str and format_str in format_map:
                return format_map[format_str]

        except Exception:
            pass

        # Fallback to filename extension
        if filename:
            ext = filename.rsplit(".", 1)[-1].lower()
            try:
                return ImageFormat(ext)
            except ValueError:
                pass

        # Check for SVG (text-based, not handled by Pillow)
        if image_data.strip().startswith(b"<?xml") or b"<svg" in image_data[:1000]:
            return ImageFormat.SVG

        raise UnsupportedFormatError(
            format="unknown", details={"message": "Could not detect image format"}
        )
