"""Typed domain models representing analytics data returned by Tinybird."""

from typing import List, Optional

from pydantic import BaseModel


class TimeSeriesPoint(BaseModel):
    timestamp: str
    visitors: int
    pageviews: int


class TopPage(BaseModel):
    path: str
    visitors: int
    pageviews: int
    bounce_rate: float


class ReferrerBreakdown(BaseModel):
    source: str
    visitors: int
    percentage: float


class CountryBreakdown(BaseModel):
    country: str
    visitors: int
    percentage: float


class DeviceBreakdown(BaseModel):
    device: str
    visitors: int
    percentage: float


class BrowserBreakdown(BaseModel):
    browser: str
    visitors: int
    percentage: float


class DashboardSnapshot(BaseModel):
    """Aggregated analytics snapshot used as context for the AI agent."""

    site_id: str
    range: str
    total_visitors: int
    unique_visitors: int
    total_pageviews: int
    avg_bounce_rate: float
    avg_session_duration: float
    time_series: List[TimeSeriesPoint] = []
    top_pages: List[TopPage] = []
    referrers: List[ReferrerBreakdown] = []
    countries: List[CountryBreakdown] = []
    devices: List[DeviceBreakdown] = []
    browsers: List[BrowserBreakdown] = []


class AnomalyEvent(BaseModel):
    metric: str
    timestamp: str
    observed_value: float
    expected_value: float
    deviation_percentage: float
    severity: str  # low | medium | high
    confidence: float  # 0..1
    description: str


class ForecastPoint(BaseModel):
    timestamp: str
    predicted_visitors: float
    lower_bound: Optional[float] = None
    upper_bound: Optional[float] = None


class Recommendation(BaseModel):
    title: str
    description: str
    category: str  # e.g. "content", "performance", "mobile", "conversion"
    priority: str  # low | medium | high
    rationale: str
