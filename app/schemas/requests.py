"""Request payload / query-param schemas for the AI API."""

from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class DateRange(str, Enum):
    LAST_24H = "last_24h"
    LAST_7D = "last_7d"
    LAST_30D = "last_30d"
    LAST_90D = "last_90d"


class ForecastHorizon(str, Enum):
    TOMORROW = "tomorrow"
    NEXT_WEEK = "next_week"
    NEXT_MONTH = "next_month"


class ChatRequest(BaseModel):
    """Payload for POST /ai/chat."""

    site_id: str = Field(..., description="Site/workspace identifier")
    query: str = Field(..., min_length=1, description="Natural language question")
    range: DateRange = Field(default=DateRange.LAST_7D)
    conversation_id: Optional[str] = Field(
        default=None, description="Optional id to correlate multi-turn conversations"
    )


class AnalyticsQueryParams(BaseModel):
    """Shared query params for GET analytics-derived endpoints."""

    site_id: str
    range: DateRange = DateRange.LAST_7D


class ForecastQueryParams(BaseModel):
    site_id: str
    horizon: ForecastHorizon = ForecastHorizon.TOMORROW
    range: DateRange = DateRange.LAST_30D


class ExplainQueryParams(BaseModel):
    site_id: str
    metric: str = Field(..., description="Metric to explain, e.g. 'traffic', 'bounce_rate'")
    range: DateRange = DateRange.LAST_7D
