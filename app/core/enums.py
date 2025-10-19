from enum import Enum


class ImageFormat(str, Enum):
    """Supported image formats with their canonical extensions."""

    PNG = "png"
    JPEG = "jpeg"
    JPG = "jpg"
    WEBP = "webp"
    AVIF = "avif"
    TIFF = "tiff"
    TIF = "tif"
    ICO = "ico"
    HEIC = "heic"
    HEIF = "heif"
    BMP = "bmp"
    SVG = "svg"

    @classmethod
    def is_raster(cls, format: "ImageFormat") -> bool:
        """Determine if format is a raster type."""
        return format not in {cls.SVG}

    @classmethod
    def is_vector(cls, format: "ImageFormat") -> bool:
        """Determine if format is a vector type."""
        return format == cls.SVG

    @classmethod
    def normalize_jpeg(cls, format: "ImageFormat") -> "ImageFormat":
        """Normalize JPG to JPEG for consistency."""
        if format == cls.JPG:
            return cls.JPEG
        return format

    @classmethod
    def normalize_tiff(cls, format: "ImageFormat") -> "ImageFormat":
        """Normalize TIF to TIFF for consistency."""
        if format == cls.TIF:
            return cls.TIFF
        return format


class ConversionStrategy(str, Enum):
    """Conversion strategy types based on source and target formats."""

    RASTER_TO_RASTER = "raster_to_raster"
    RASTER_TO_VECTOR = "raster_to_vector"
    VECTOR_TO_RASTER = "vector_to_raster"
    VECTOR_TO_VECTOR = "vector_to_vector"
