from fastapi import APIRouter
from app.schemas.requests import HealthResponse
from app.core.config import settings

router = APIRouter(tags=["Health"])


@router.get(
    "/health",
    response_model=HealthResponse,
    summary="Health Check",
    description="Returns the health status of the API service",
)
async def health_check() -> HealthResponse:
    """
    Health check endpoint for monitoring and load balancers.

    This endpoint provides essential service metadata and confirms
    the service is operational. It's intentionally simple and fast
    to ensure reliable health monitoring.
    """
    return HealthResponse(
        status="healthy", version=settings.app_version, environment=settings.environment
    )
