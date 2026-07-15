"""GET /ai/insights -- generate analytics insights."""

from __future__ import annotations

from fastapi import APIRouter, Query, Request

from app.schemas.common import APIResponse
from app.schemas.requests import DateRange
from app.services.insight_service import get_insight_service
from app.utils.responses import build_response

router = APIRouter(prefix="/ai", tags=["insights"])


@router.get("/insights", response_model=APIResponse)
async def get_insights(
    request: Request,
    site_id: str = Query(..., description="Site identifier"),
    range: DateRange = Query(default=DateRange.LAST_7D),
) -> APIResponse:
    service = get_insight_service()
    result = await service.generate_insights(site_id=site_id, date_range=range.value)
    return build_response(
        data=result["data"],
        message=result["message"] or "Insights generated",
        site_id=site_id,
        date_range=range.value,
        request_id=request.headers.get("x-request-id"),
    )
