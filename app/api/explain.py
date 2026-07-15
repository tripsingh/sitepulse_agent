"""GET /ai/explain -- explain dashboard metrics."""

from __future__ import annotations

from fastapi import APIRouter, Query, Request

from app.schemas.common import APIResponse
from app.schemas.requests import DateRange
from app.services.analytics_service import get_analytics_service
from app.utils.responses import build_response

router = APIRouter(prefix="/ai", tags=["explain"])


@router.get("/explain", response_model=APIResponse)
async def explain_metric(
    request: Request,
    site_id: str = Query(..., description="Site identifier"),
    metric: str = Query(..., description="Metric to explain, e.g. 'traffic'"),
    range: DateRange = Query(default=DateRange.LAST_7D),
) -> APIResponse:
    service = get_analytics_service()
    result = await service.explain(site_id=site_id, metric=metric, date_range=range.value)
    return build_response(
        data=result["data"],
        message=result["message"] or f"Explanation generated for {metric}",
        site_id=site_id,
        date_range=range.value,
        request_id=request.headers.get("x-request-id"),
        extra={"metric": metric},
    )
