# app/core/security.py
from fastapi import Security, HTTPException, Depends
from fastapi.security import APIKeyHeader
from starlette.status import HTTP_401_UNAUTHORIZED, HTTP_403_FORBIDDEN
import hmac
from app.core.config import settings

# Choose header name. X-API-Key is simple and common; Authorization: Bearer <token> also works.
api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


async def require_api_key(api_key: str = Security(api_key_header)):
    expected_secret = settings.api_key.get_secret_value() if settings.api_key else None

    if not expected_secret:
        # Fail closed in production, but during dev you might allow no key.
        raise HTTPException(
            status_code=HTTP_401_UNAUTHORIZED,
            detail="API key not configured on server",
        )

    if not api_key:
        raise HTTPException(
            status_code=HTTP_401_UNAUTHORIZED,
            detail="Missing X-API-Key header",
        )

    # Constant-time comparison to avoid timing attacks
    if not hmac.compare_digest(api_key, expected_secret):
        raise HTTPException(
            status_code=HTTP_403_FORBIDDEN,
            detail="Invalid API Key",
        )

    return True
