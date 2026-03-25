"""
Image Manipulation API - Entry Point

This is the minimal entry point for the application. All business logic,
routes, and configurations are organized in their respective modules.

To run:
    uvicorn main:app --reload
"""

from fastapi import FastAPI, Request, Depends
from app.core.security import require_api_key
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from app.core.config import settings
from app.core.exceptions import ImageAPIException
from app.api.routes import conversion, health, enhancement


# Initialize FastAPI application
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="""
    A robust, modular image manipulation API supporting conversion between
    multiple image formats with optional transformations and AI-powered enhancement.

    **Features:**
    - Format conversion (PNG, JPEG, WEBP, AVIF, TIFF, SVG, and more)
    - Image resizing with automatic aspect ratio
    - Quality control for lossy formats
    - Batch processing
    - SVG support (vector ↔ raster)
    - AI-powered image enhancement (RealESRGAN)
    - Enhancement with resizing options
    """,
    docs_url="/docs",
    redoc_url="/redoc",
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=settings.allow_credentials,
    allow_methods=settings.cors_methods,
    allow_headers=settings.cors_headers,
)


# Global exception handler for custom exceptions
@app.exception_handler(ImageAPIException)
async def image_api_exception_handler(request: Request, exc: ImageAPIException):
    """
    Centralized exception handling for all ImageAPIException subclasses.

    This provides consistent error responses across the API and ensures
    sensitive implementation details are not leaked to clients.
    """
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": {"message": exc.message, "details": exc.details}},
    )


# Register route modules
app.include_router(health.router)
app.include_router(conversion.router, dependencies=[Depends(require_api_key)])
app.include_router(enhancement.router, dependencies=[Depends(require_api_key)])


# Root endpoint
@app.get(
    "/",
    tags=["Root"],
    summary="API Root",
    description="Returns basic API information and links to documentation",
)
async def root():
    """
    Root endpoint providing API metadata and navigation.

    This serves as the entry point for API discovery, helping clients
    understand available endpoints and capabilities.
    """
    return {
        "message": f"Welcome to {settings.app_name}",
        "version": settings.app_version,
        "documentation": {"interactive": "/docs", "redoc": "/redoc"},
        "endpoints": {
            "health": "/health",
            "convert_single": "/convert/",
            "convert_batch": "/convert/batch",
            "list_formats": "/convert/formats",
            "enhance": "/enhance/",
            "enhance_and_resize": "/enhance/resize/",
        },
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.is_development,
    )
