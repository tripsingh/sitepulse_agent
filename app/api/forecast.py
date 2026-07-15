"""GET /ai/forecast -- forecast traffic."""

from __future__ import annotations

from fastapi import APIRouter, Query, Request

from app.schemas.common import APIResponse
from app.schemas.requests import DateRange, ForecastHorizon
from app.services.forecast_service import get_forecast_service
from app.utils.responses import build_response

router = APIRouter(prefix="/ai", tags=["forecast"])


@router.get("/forecast", response_model=APIResponse)
async def get_forecast(
    request: Request,
    site_id: str = Query(..., description="Site identifier"),
    horizon: ForecastHorizon = Query(default=ForecastHorizon.TOMORROW),
    range: DateRange = Query(default=DateRange.LAST_30D),
) -> APIResponse:
    service = get_forecast_service()
    result = await service.generate_forecast(
        site_id=site_id, date_range=range.value, horizon=horizon.value
    )
    return build_response(
        data=result["data"],
        message=result["message"] or "Forecast generated",
        site_id=site_id,
        date_range=range.value,
        request_id=request.headers.get("x-request-id"),
        extra={"horizon": horizon.value},
    )
