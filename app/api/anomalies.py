"""GET /ai/anomalies -- detect anomalies."""

from __future__ import annotations

from fastapi import APIRouter, Query, Request

from app.schemas.common import APIResponse
from app.schemas.requests import DateRange
from app.services.anomaly_service import get_anomaly_service
from app.utils.responses import build_response

router = APIRouter(prefix="/ai", tags=["anomalies"])


@router.get("/anomalies", response_model=APIResponse)
async def get_anomalies(
    request: Request,
    site_id: str = Query(..., description="Site identifier"),
    range: DateRange = Query(default=DateRange.LAST_7D),
) -> APIResponse:
    service = get_anomaly_service()
    result = await service.detect_anomalies(site_id=site_id, date_range=range.value)
    return build_response(
        data=result["data"],
        message=result["message"] or "Anomaly detection complete",
        site_id=site_id,
        date_range=range.value,
        request_id=request.headers.get("x-request-id"),
    )
