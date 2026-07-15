"""GET /health -- liveness/readiness probe."""

from __future__ import annotations

from fastapi import APIRouter

from app.config.settings import settings
from app.schemas.common import APIResponse
from app.utils.responses import build_response

router = APIRouter(tags=["health"])


@router.get("/health", response_model=APIResponse)
async def health_check() -> APIResponse:
    return build_response(
        data={
            "status": "ok",
            "service": settings.APP_NAME,
            "version": settings.APP_VERSION,
            "env": settings.ENV,
        },
        message="Service is healthy",
    )
