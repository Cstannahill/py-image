from pydantic import BaseModel, Field, field_validator
from typing import Optional
from app.core.enums import ImageFormat


class ConversionRequest(BaseModel):
    """Request schema for image format conversion."""

    target_format: ImageFormat = Field(
        ..., description="Target image format for conversion"
    )

    quality: Optional[int] = Field(
        None,
        ge=1,
        le=100,
        description="Output quality for lossy formats (1-100, where 100 is highest quality)",
    )

    width: Optional[int] = Field(
        None,
        gt=0,
        le=10000,
        description="Target width in pixels (maintains aspect ratio if height not specified)",
    )

    height: Optional[int] = Field(
        None,
        gt=0,
        le=10000,
        description="Target height in pixels (maintains aspect ratio if width not specified)",
    )

    dpi: Optional[int] = Field(
        None,
        gt=0,
        le=600,
        description="DPI for vector-to-raster conversions (SVG only)",
    )

    scale: Optional[float] = Field(
        None,
        gt=0,
        le=10.0,
        description="Scale factor for vector-to-raster conversions (SVG only)",
    )

    @field_validator("quality")
    @classmethod
    def validate_quality(cls, v: Optional[int], info) -> Optional[int]:
        """Ensure quality is only used with appropriate formats."""
        if v is not None:
            lossy_formats = {
                ImageFormat.JPEG,
                ImageFormat.JPG,
                ImageFormat.WEBP,
                ImageFormat.AVIF,
            }
            # Note: We can't access target_format here in field validator
            # This will be validated in the service layer
        return v

    class Config:
        json_schema_extra = {
            "example": {"target_format": "webp", "quality": 85, "width": 1920}
        }


class BatchConversionRequest(BaseModel):
    """Request schema for batch image conversions."""

    target_format: ImageFormat = Field(
        ..., description="Target image format for all conversions"
    )

    quality: Optional[int] = Field(
        None, ge=1, le=100, description="Output quality for lossy formats"
    )

    preserve_names: bool = Field(
        True, description="Preserve original filenames in output"
    )


class HealthResponse(BaseModel):
    """Health check response schema."""

    status: str
    version: str
    environment: str
