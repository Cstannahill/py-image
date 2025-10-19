from fastapi import APIRouter, UploadFile, File, Depends, Form
from fastapi.responses import StreamingResponse
from typing import Optional, Annotated
from app.core.enums import ImageFormat
from app.services.image_service import ImageService
from app.schemas.requests import ConversionRequest

router = APIRouter(prefix="/convert", tags=["Conversion"])


def get_image_service() -> ImageService:
    """
    Dependency injection for ImageService.

    This factory pattern allows for easy testing (mock injection)
    and potential future enhancements like service pooling or
    per-request service instances with specific configurations.
    """
    return ImageService()


@router.post(
    "/",
    summary="Convert Image Format",
    description="""
    Convert an image from one format to another with optional transformations.
    
    **Supported Formats:**
    - Raster: PNG, JPEG/JPG, WEBP, AVIF, TIFF/TIF, ICO, BMP, HEIC/HEIF
    - Vector: SVG
    
    **Optional Transformations:**
    - Resize (width/height with automatic aspect ratio)
    - Quality adjustment (for lossy formats)
    - DPI/scale settings (for SVG conversions)
    
    **Returns:** Converted image file with appropriate MIME type
    """,
    responses={
        200: {
            "description": "Successfully converted image",
            "content": {"image/*": {}},
        },
        400: {"description": "Invalid request or unsupported format"},
        413: {"description": "File size exceeds maximum limit"},
        422: {"description": "Conversion failed"},
    },
)
async def convert_image(
    file: Annotated[UploadFile, File(description="Image file to convert")],
    target_format: Annotated[ImageFormat, Form(description="Target image format")],
    quality: Annotated[
        Optional[int],
        Form(description="Quality (1-100) for lossy formats", ge=1, le=100),
    ] = None,
    width: Annotated[
        Optional[int], Form(description="Target width in pixels", gt=0, le=10000)
    ] = None,
    height: Annotated[
        Optional[int], Form(description="Target height in pixels", gt=0, le=10000)
    ] = None,
    dpi: Annotated[
        Optional[int],
        Form(description="DPI for SVG-to-raster conversion", gt=0, le=600),
    ] = None,
    scale: Annotated[
        Optional[float],
        Form(description="Scale factor for SVG-to-raster", gt=0, le=10.0),
    ] = None,
    service: ImageService = Depends(get_image_service),
) -> StreamingResponse:
    """
    Single image conversion endpoint.

    This route demonstrates the thin controller pattern:
    - Minimal logic in the route handler
    - Request parameter extraction and binding
    - Delegation to service layer for business logic
    - Response formatting and streaming

    The route is purely concerned with HTTP concerns while the service
    handles all conversion logic.
    """
    # Read uploaded file
    image_data = await file.read()

    # Detect source format from file
    source_format = service.detect_format(image_data, file.filename)

    # Perform conversion via service layer
    converted_data, output_filename = service.convert_image(
        image_data=image_data,
        source_format=source_format,
        target_format=target_format,
        quality=quality,
        width=width,
        height=height,
        dpi=dpi,
        scale=scale,
    )

    # Determine MIME type for response
    mime_type = _get_mime_type(target_format)

    # Stream response to handle large files efficiently
    return StreamingResponse(
        converted_data,
        media_type=mime_type,
        headers={"Content-Disposition": f'attachment; filename="{output_filename}"'},
    )


@router.post(
    "/batch",
    summary="Batch Convert Images",
    description="""
    Convert multiple images to the same target format.
    
    All images will be converted using the same parameters. This is more
    efficient than individual conversions when processing multiple files
    with identical target specifications.
    
    **Returns:** ZIP archive containing all converted images
    """,
    responses={
        200: {
            "description": "Successfully converted images",
            "content": {"application/zip": {}},
        },
        400: {"description": "Invalid request"},
        413: {"description": "Total file size exceeds limit"},
    },
)
async def batch_convert_images(
    files: Annotated[list[UploadFile], File(description="Image files to convert")],
    target_format: Annotated[
        ImageFormat, Form(description="Target format for all images")
    ],
    quality: Annotated[
        Optional[int],
        Form(description="Quality (1-100) for lossy formats", ge=1, le=100),
    ] = None,
    preserve_names: Annotated[
        bool, Form(description="Preserve original filenames")
    ] = True,
    service: ImageService = Depends(get_image_service),
) -> StreamingResponse:
    """
    Batch conversion endpoint for multiple files.

    This endpoint processes multiple files in a single request, packaging
    the results as a ZIP archive. It demonstrates:
    - Handling multiple file uploads
    - Preserving/transforming filenames
    - Creating in-memory ZIP archives
    - Streaming large responses
    """
    import zipfile
    from io import BytesIO

    # Create in-memory ZIP file
    zip_buffer = BytesIO()

    with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zip_file:
        for idx, file in enumerate(files):
            # Read file
            image_data = await file.read()

            # Detect source format
            source_format = service.detect_format(image_data, file.filename)

            # Convert image
            converted_data, default_filename = service.convert_image(
                image_data=image_data,
                source_format=source_format,
                target_format=target_format,
                quality=quality,
            )

            # Determine output filename
            if preserve_names and file.filename:
                # Replace extension while preserving base name
                base_name = file.filename.rsplit(".", 1)[0]
                output_filename = f"{base_name}.{target_format.value}"
            else:
                # Use index-based naming
                output_filename = f"image_{idx + 1}.{target_format.value}"

            # Add to ZIP
            zip_file.writestr(output_filename, converted_data.getvalue())

    # Reset buffer for reading
    zip_buffer.seek(0)

    return StreamingResponse(
        zip_buffer,
        media_type="application/zip",
        headers={"Content-Disposition": 'attachment; filename="converted_images.zip"'},
    )


@router.get(
    "/formats",
    summary="List Supported Formats",
    description="Returns a list of all supported image formats",
    response_model=dict,
)
async def list_formats():
    """
    Enumerate supported formats for API discovery.

    This endpoint helps clients understand API capabilities without
    requiring external documentation. It demonstrates self-documenting
    API design principles.
    """
    formats = {
        "raster": [
            {"format": "png", "description": "Portable Network Graphics (lossless)"},
            {
                "format": "jpeg",
                "description": "JPEG (lossy, no transparency)",
                "aliases": ["jpg"],
            },
            {
                "format": "webp",
                "description": "WebP (lossy/lossless, supports transparency)",
            },
            {"format": "avif", "description": "AVIF (lossy/lossless, modern format)"},
            {
                "format": "tiff",
                "description": "TIFF (lossless, large files)",
                "aliases": ["tif"],
            },
            {"format": "bmp", "description": "Bitmap (uncompressed)"},
            {"format": "ico", "description": "Windows Icon"},
            {
                "format": "heic",
                "description": "HEIC/HEIF (Apple format)",
                "aliases": ["heif"],
            },
        ],
        "vector": [{"format": "svg", "description": "Scalable Vector Graphics"}],
    }

    return {
        "supported_formats": formats,
        "notes": {
            "svg_conversion": "SVG-to-raster produces high-quality output. Raster-to-SVG creates an embedded wrapper, not true vectorization.",
            "quality_parameter": "Quality applies only to lossy formats (JPEG, WEBP, AVIF)",
            "transparency": "PNG, WEBP, TIFF, and ICO support transparency. Alpha channels are automatically handled during conversion.",
        },
    }


def _get_mime_type(format: ImageFormat) -> str:
    """
    Map ImageFormat enum to MIME type.

    Provides correct Content-Type headers for HTTP responses,
    ensuring browsers and clients handle the files correctly.
    """
    mime_map = {
        ImageFormat.PNG: "image/png",
        ImageFormat.JPEG: "image/jpeg",
        ImageFormat.JPG: "image/jpeg",
        ImageFormat.WEBP: "image/webp",
        ImageFormat.AVIF: "image/avif",
        ImageFormat.TIFF: "image/tiff",
        ImageFormat.TIF: "image/tiff",
        ImageFormat.ICO: "image/x-icon",
        ImageFormat.BMP: "image/bmp",
        ImageFormat.HEIC: "image/heic",
        ImageFormat.HEIF: "image/heif",
        ImageFormat.SVG: "image/svg+xml",
    }
    return mime_map.get(format, "application/octet-stream")
