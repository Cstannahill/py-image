"""
AI Image Enhancement Endpoints
"""

from functools import lru_cache
import logging

from fastapi import APIRouter, File, UploadFile, HTTPException, Depends
from fastapi.responses import StreamingResponse
from typing import Optional

from app.services.enhancement_service import EnhancementService
from app.core.config import settings

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/enhance",
    tags=["enhancement"],
    responses={404: {"description": "Not found"}},
)


@lru_cache(maxsize=1)
def get_enhancement_service():
    return EnhancementService(model_dir=settings.model_dir)


@router.post(
    "/",
    summary="Enhance image with AI upscaling (4x)",
    response_description="Enhanced image",
)
async def enhance_image(
    file: UploadFile = File(...),
    enhancement_service: EnhancementService = Depends(get_enhancement_service),
):
    """
    Enhance an uploaded image using AI-powered upscaling.

    - **file**: Image file to enhance
    - Returns: Enhanced image (4x original size) as PNG
    """
    # Validate file type
    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(
            status_code=400,
            detail="File must be an image",
        )

    # Read file content
    image_data = await file.read()

    # Validate file size (reuse existing limit or set enhancement-specific limit)
    max_size = settings.max_enhancement_file_size
    if len(image_data) > max_size:
        raise HTTPException(
            status_code=413,
            detail=f"File too large. Maximum size is {max_size // (1024 * 1024)}MB",
        )

    try:
        # Process image in thread pool to avoid blocking event loop
        from fastapi.concurrency import run_in_threadpool

        enhanced_bytesio, orig_w, orig_h, new_w, new_h = await run_in_threadpool(
            enhancement_service.enhance_image, image_data
        )

        # Prepare response
        enhanced_bytesio.seek(0)
        filename = f"enhanced_{file.filename or 'image'}"

        return StreamingResponse(
            enhanced_bytesio,
            media_type="image/png",
            headers={
                "Content-Disposition": f"attachment; filename={filename}",
                "X-Original-Dimensions": f"{orig_w}x{orig_h}",
                "X-Enhanced-Dimensions": f"{new_w}x{new_h}",
                "X-Scale-Factor": "4",
            },
        )

    except Exception as e:
        logger.error(f"Error enhancing image: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Image enhancement failed: {str(e)}",
        )


@router.post(
    "/resize/",
    summary="Enhance image then resize to target dimensions",
    response_description="Enhanced and resized image",
)
async def enhance_and_resize_image(
    file: UploadFile = File(...),
    target_size: Optional[int] = None,
    scale_factor: Optional[float] = None,
    width: Optional[int] = None,
    height: Optional[int] = None,
    enhancement_service: EnhancementService = Depends(get_enhancement_service),
):
    """
    Enhance an uploaded image using AI upscaling then resize to target dimensions.

    - **file**: Image file to process
    - **target_size**: Target size in pixels (creates square or uses as max dimension)
    - **scale_factor**: Scale factor (e.g., 0.25 to resize 4096→1024)
    - **width**: Target width in pixels (requires height)
    - **height**: Target height in pixels (requires width)
    - Returns: Processed image as PNG

    Note: Provide exactly one of target_size, scale_factor, or both width and height.
    """
    # Validate file type
    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(
            status_code=400,
            detail="File must be an image",
        )

    # Validate resize parameters
    param_count = sum([bool(target_size), bool(scale_factor), bool(width and height)])
    if param_count != 1:
        raise HTTPException(
            status_code=400,
            detail="Must provide exactly one of: target_size, scale_factor, or both width and height",
        )

    # Convert width/height to dimensions tuple if provided
    dimensions = None
    if width is not None and height is not None:
        dimensions = (width, height)

    # Read file content
    image_data = await file.read()

    # Validate file size
    max_size = settings.max_enhancement_file_size
    if len(image_data) > max_size:
        raise HTTPException(
            status_code=413,
            detail=f"File too large. Maximum size is {max_size // (1024 * 1024)}MB",
        )

    try:
        # Process image in thread pool to avoid blocking event loop
        from fastapi.concurrency import run_in_threadpool

        processed_bytesio, orig_w, orig_h, final_w, final_h = await run_in_threadpool(
            enhancement_service.enhance_and_resize,
            image_data,
            target_size,
            scale_factor,
            dimensions,
        )

        # Prepare response
        processed_bytesio.seek(0)
        filename = f"enhanced_resized_{file.filename or 'image'}"

        return StreamingResponse(
            processed_bytesio,
            media_type="image/png",
            headers={
                "Content-Disposition": f"attachment; filename={filename}",
                "X-Original-Dimensions": f"{orig_w}x{orig_h}",
                "X-Final-Dimensions": f"{final_w}x{final_h}",
                "X-Process-Type": "enhance-and-resize",
            },
        )

    except Exception as e:
        logger.error(f"Error enhancing and resizing image: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Image enhancement and resizing failed: {str(e)}",
        )
