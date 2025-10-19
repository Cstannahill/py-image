from io import BytesIO
from typing import Optional
from PIL import Image
import cairosvg
from svglib.svglib import svg2rlg
from reportlab.graphics import renderPM
from app.core.enums import ImageFormat
from app.core.exceptions import ConversionError, UnsupportedFormatError
from app.core.config import settings
from .base import ImageConverter


class SVGConverter(ImageConverter):
    """
    Handles SVG conversions using specialized vector graphics libraries.

    Conversion Paths:
    - SVG → Raster: Uses CairoSVG for high-quality rasterization
    - Raster → SVG: Uses svglib/reportlab (limited tracing capability)

    Note: True raster-to-vector conversion (image tracing) is not implemented
    as it requires specialized algorithms (potrace, autotrace). The raster→SVG
    path creates a simple SVG wrapper around the raster image.
    """

    def can_handle(
        self, source_format: ImageFormat, target_format: ImageFormat
    ) -> bool:
        """Check if conversion involves SVG."""
        return source_format == ImageFormat.SVG or target_format == ImageFormat.SVG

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
        """Route to appropriate conversion method based on source/target pair."""

        if source_format == ImageFormat.SVG and target_format != ImageFormat.SVG:
            return self._svg_to_raster(
                image_data, target_format, width, height, dpi, scale
            )

        elif source_format != ImageFormat.SVG and target_format == ImageFormat.SVG:
            return self._raster_to_svg(image_data, source_format)

        else:
            # SVG to SVG (pass-through, though could apply transformations)
            output = BytesIO(image_data)
            output.seek(0)
            return output

    def _svg_to_raster(
        self,
        svg_data: bytes,
        target_format: ImageFormat,
        width: Optional[int],
        height: Optional[int],
        dpi: Optional[int],
        scale: Optional[float],
    ) -> BytesIO:
        """
        Convert SVG to raster format using CairoSVG.

        CairoSVG provides high-quality rendering by leveraging Cairo's
        vector graphics library, which properly handles SVG's complex features
        (gradients, filters, etc.).
        """
        try:
            # Determine output parameters
            output_dpi = dpi or settings.default_svg_dpi
            output_scale = scale or settings.default_svg_scale

            # CairoSVG supports direct PNG output, others need conversion
            if target_format == ImageFormat.PNG:
                png_data = cairosvg.svg2png(
                    bytestring=svg_data,
                    output_width=width,
                    output_height=height,
                    scale=int(output_scale),
                    dpi=output_dpi,
                )
                if not png_data:
                    raise ConversionError(
                        "CairoSVG failed to produce PNG data from SVG.",
                        details={"target": "PNG"},
                    )
                output = BytesIO(png_data)
                output.seek(0)
                return output

            else:
                # Convert to PNG first, then to target format
                png_data = cairosvg.svg2png(
                    bytestring=svg_data,
                    output_width=width,
                    output_height=height,
                    scale=int(output_scale),
                    dpi=output_dpi,
                )

                # Use PIL to convert PNG to target format
                from .raster_converter import RasterConverter

                if not png_data:
                    raise ConversionError(
                        "CairoSVG failed to produce PNG data from SVG.",
                        details={"target": "PNG"},
                    )
                raster_converter = RasterConverter()
                return raster_converter.convert(
                    image_data=png_data,
                    source_format=ImageFormat.PNG,
                    target_format=target_format,
                    quality=None,  # Will use defaults
                    width=None,  # Already sized by CairoSVG
                    height=None,
                )

        except Exception as e:
            raise ConversionError(
                f"Failed to convert SVG to {target_format.value}: {str(e)}",
                details={"target": target_format.value},
            )

    def _raster_to_svg(self, image_data: bytes, source_format: ImageFormat) -> BytesIO:
        """
        Create SVG wrapper around raster image.

        IMPORTANT: This is NOT true vectorization/tracing. It embeds the
        raster image as base64 within an SVG container. True vectorization
        would require specialized tracing algorithms.

        This approach is useful for:
        - Embedding rasters in SVG-based workflows
        - Adding vector elements to raster images later
        - SVG-based responsive image techniques
        """
        try:
            # Load raster to get dimensions
            from PIL import Image

            img = Image.open(BytesIO(image_data))
            width, height = img.size

            # Convert to base64 for SVG embedding
            import base64

            b64_data = base64.b64encode(image_data).decode("utf-8")

            # Determine MIME type
            mime_map = {
                ImageFormat.PNG: "image/png",
                ImageFormat.JPEG: "image/jpeg",
                ImageFormat.JPG: "image/jpeg",
                ImageFormat.WEBP: "image/webp",
                ImageFormat.BMP: "image/bmp",
            }
            mime_type = mime_map.get(source_format, "image/png")

            # Create SVG with embedded image
            svg_content = f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" 
     xmlns:xlink="http://www.w3.org/1999/xlink"
     width="{width}" 
     height="{height}"
     viewBox="0 0 {width} {height}">
  <image 
    width="{width}" 
    height="{height}" 
    xlink:href="data:{mime_type};base64,{b64_data}"
  />
</svg>"""

            output = BytesIO(svg_content.encode("utf-8"))
            output.seek(0)
            return output

        except Exception as e:
            raise ConversionError(
                f"Failed to create SVG from {source_format.value}: {str(e)}",
                details={"source": source_format.value},
            )
