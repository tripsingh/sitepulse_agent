"""GET /ai/recommendations -- generate recommendations."""

from __future__ import annotations

from fastapi import APIRouter, Query, Request

from app.schemas.common import APIResponse
from app.schemas.requests import DateRange
from app.services.recommendation_service import get_recommendation_service
from app.utils.responses import build_response

router = APIRouter(prefix="/ai", tags=["recommendations"])


@router.get("/recommendations", response_model=APIResponse)
async def get_recommendations(
    request: Request,
    site_id: str = Query(..., description="Site identifier"),
    range: DateRange = Query(default=DateRange.LAST_7D),
) -> APIResponse:
    service = get_recommendation_service()
    result = await service.generate_recommendations(site_id=site_id, date_range=range.value)
    return build_response(
        data=result["data"],
        message=result["message"] or "Recommendations generated",
        site_id=site_id,
        date_range=range.value,
        request_id=request.headers.get("x-request-id"),
    )
