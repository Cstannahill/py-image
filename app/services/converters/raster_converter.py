from io import BytesIO
from typing import Optional
from PIL import Image
import pillow_heif
from app.core.enums import ImageFormat
from app.core.exceptions import ConversionError, InvalidImageError
from app.core.config import settings
from .base import ImageConverter


# Register HEIF/HEIC opener with Pillow
pillow_heif.register_heif_opener()


class RasterConverter(ImageConverter):
    """
    Handles conversions between raster image formats using Pillow.

    Supports: PNG, JPEG, WEBP, AVIF, TIFF, ICO, BMP, HEIC/HEIF

    This converter implements intelligent format handling including:
    - Automatic alpha channel management (preserve/remove as needed)
    - Format-specific quality optimization
    - EXIF data preservation where applicable
    """

    # Formats that support transparency
    ALPHA_FORMATS = {
        ImageFormat.PNG,
        ImageFormat.WEBP,
        ImageFormat.TIFF,
        ImageFormat.ICO,
    }

    # Formats that use quality parameter
    QUALITY_FORMATS = {
        ImageFormat.JPEG,
        ImageFormat.JPG,
        ImageFormat.WEBP,
        ImageFormat.AVIF,
    }

    # Pillow format names (normalized)
    PILLOW_FORMAT_MAP = {
        ImageFormat.PNG: "PNG",
        ImageFormat.JPEG: "JPEG",
        ImageFormat.JPG: "JPEG",
        ImageFormat.WEBP: "WEBP",
        ImageFormat.AVIF: "AVIF",
        ImageFormat.TIFF: "TIFF",
        ImageFormat.TIF: "TIFF",
        ImageFormat.ICO: "ICO",
        ImageFormat.BMP: "BMP",
        ImageFormat.HEIC: "HEIF",
        ImageFormat.HEIF: "HEIF",
    }

    def can_handle(
        self, source_format: ImageFormat, target_format: ImageFormat
    ) -> bool:
        """Check if both formats are raster types."""
        return (
            ImageFormat.is_raster(source_format)
            and ImageFormat.is_raster(target_format)
            and source_format != ImageFormat.SVG
            and target_format != ImageFormat.SVG
        )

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
        """Convert between raster formats with optional resizing."""

        try:
            # Load image
            image = Image.open(BytesIO(image_data))

            # Resize if dimensions specified
            if width or height:
                new_dimensions = self.calculate_dimensions(
                    image.width, image.height, width, height
                )
                image = image.resize(new_dimensions, Image.Resampling.LANCZOS)

            # Handle alpha channel based on target format
            image = self._handle_alpha_channel(image, target_format)

            # Convert to target format
            output_buffer = BytesIO()
            save_kwargs = self._get_save_kwargs(target_format, quality, image)

            pillow_format = self.PILLOW_FORMAT_MAP[target_format]
            image.save(output_buffer, format=pillow_format, **save_kwargs)

            output_buffer.seek(0)
            return output_buffer

        except Image.UnidentifiedImageError as e:
            raise InvalidImageError(f"Cannot identify image format: {str(e)}")
        except Exception as e:
            raise ConversionError(
                f"Failed to convert {source_format.value} to {target_format.value}: {str(e)}",
                details={"source": source_format.value, "target": target_format.value},
            )

    def _handle_alpha_channel(
        self, image: Image.Image, target_format: ImageFormat
    ) -> Image.Image:
        """
        Intelligently handle alpha channel based on source and target formats.

        Strategy:
        - If target supports alpha and source has alpha: preserve it
        - If target doesn't support alpha but source has alpha: composite onto white
        - Otherwise: leave as-is
        """
        has_alpha = image.mode in ("RGBA", "LA", "PA")
        target_supports_alpha = target_format in self.ALPHA_FORMATS

        if has_alpha and not target_supports_alpha:
            # Composite alpha channel onto white background
            background = Image.new("RGB", image.size, (255, 255, 255))
            if image.mode == "RGBA":
                background.paste(image, mask=image.split()[3])
            else:
                background.paste(image)
            return background

        elif not has_alpha and target_format == ImageFormat.PNG:
            # Convert to RGBA for PNG to ensure consistency
            return image.convert("RGBA")

        elif (
            target_format in {ImageFormat.JPEG, ImageFormat.JPG} and image.mode != "RGB"
        ):
            # JPEG requires RGB
            return image.convert("RGB")

        return image

    def _get_save_kwargs(
        self, target_format: ImageFormat, quality: Optional[int], image: Image.Image
    ) -> dict:
        """
        Build format-specific save parameters.

        Each format has optimal default settings that balance quality and file size.
        User-specified quality overrides defaults for lossy formats.
        """
        kwargs = {}

        # Quality parameter for lossy formats
        if target_format in self.QUALITY_FORMATS:
            if quality is not None:
                kwargs["quality"] = quality
            else:
                # Format-specific quality defaults
                if target_format in {ImageFormat.JPEG, ImageFormat.JPG}:
                    kwargs["quality"] = settings.default_jpeg_quality
                elif target_format == ImageFormat.WEBP:
                    kwargs["quality"] = settings.default_webp_quality
                elif target_format == ImageFormat.AVIF:
                    kwargs["quality"] = settings.default_avif_quality

        # Optimization flags
        if target_format == ImageFormat.PNG:
            kwargs["optimize"] = True

        # Progressive JPEG for better web performance
        if target_format in {ImageFormat.JPEG, ImageFormat.JPG}:
            kwargs["progressive"] = True
            kwargs["optimize"] = True

        # Preserve EXIF data where possible
        if hasattr(image, "info") and "exif" in image.info:
            if target_format in {ImageFormat.JPEG, ImageFormat.JPG, ImageFormat.WEBP}:
                kwargs["exif"] = image.info["exif"]

        return kwargs
