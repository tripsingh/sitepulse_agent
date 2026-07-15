"""Helper to build the standard API response envelope."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Optional

from app.schemas.common import APIResponse, ResponseMetadata


def build_response(
    data: Any,
    message: str = "OK",
    success: bool = True,
    site_id: Optional[str] = None,
    date_range: Optional[str] = None,
    request_id: Optional[str] = None,
    extra: Optional[dict] = None,
) -> APIResponse:
    return APIResponse(
        success=success,
        message=message,
        data=data,
        metadata=ResponseMetadata(
            request_id=request_id,
            site_id=site_id,
            range=date_range,
            generated_at=datetime.now(timezone.utc).isoformat(),
            extra=extra,
        ),
    )
