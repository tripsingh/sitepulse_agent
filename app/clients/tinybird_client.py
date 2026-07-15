"""
Dedicated Tinybird (ClickHouse) client.

This is the ONLY place in the codebase allowed to make HTTP requests to
Tinybird. It centralizes authentication, retry logic, timeout handling,
and error handling, and returns typed domain models.
"""

from __future__ import annotations

import asyncio
from typing import Any, Dict, List, Optional

import httpx

from app.config.logging_config import get_logger
from app.config.settings import settings
from app.models.analytics import (
    BrowserBreakdown,
    CountryBreakdown,
    DashboardSnapshot,
    DeviceBreakdown,
    ReferrerBreakdown,
    TimeSeriesPoint,
    TopPage,
)
from app.utils.exceptions import TinybirdClientError, TinybirdTimeoutError

logger = get_logger(__name__)


class TinybirdClient:
    """Async HTTP client wrapping Tinybird's Query API."""

    def __init__(
        self,
        host: Optional[str] = None,
        token: Optional[str] = None,
        timeout: Optional[int] = None,
        max_retries: Optional[int] = None,
        backoff_seconds: Optional[float] = None,
    ) -> None:
        self._host = (host or settings.TINYBIRD_HOST).rstrip("/")
        self._token = token or settings.TINYBIRD_TOKEN
        self._timeout = timeout or settings.TIMEOUT
        self._max_retries = max_retries if max_retries is not None else settings.MAX_RETRIES
        self._backoff = backoff_seconds or settings.RETRY_BACKOFF_SECONDS

    def _headers(self) -> Dict[str, str]:
        return {"Authorization": f"Bearer {self._token}"}

    async def _request(
        self, endpoint: str, params: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Perform a GET request against a Tinybird pipe with retries."""
        url = f"{self._host}/v0/pipes/{endpoint}.json"
        last_error: Optional[Exception] = None

        for attempt in range(1, self._max_retries + 1):
            try:
                async with httpx.AsyncClient(timeout=self._timeout) as client:
                    response = await client.get(
                        url, params=params or {}, headers=self._headers()
                    )
                response.raise_for_status()
                return response.json()
            except httpx.TimeoutException as exc:
                last_error = exc
                logger.warning(
                    "Tinybird request timed out (attempt %s/%s): %s",
                    attempt,
                    self._max_retries,
                    endpoint,
                )
            except httpx.HTTPStatusError as exc:
                # Do not retry on 4xx client errors (bad request / auth).
                if 400 <= exc.response.status_code < 500:
                    logger.error("Tinybird client error on %s: %s", endpoint, exc)
                    raise TinybirdClientError(
                        f"Tinybird request to '{endpoint}' failed with "
                        f"status {exc.response.status_code}"
                    ) from exc
                last_error = exc
                logger.warning(
                    "Tinybird server error (attempt %s/%s) on %s: %s",
                    attempt,
                    self._max_retries,
                    endpoint,
                    exc,
                )
            except httpx.HTTPError as exc:
                last_error = exc
                logger.warning(
                    "Tinybird transport error (attempt %s/%s) on %s: %s",
                    attempt,
                    self._max_retries,
                    endpoint,
                    exc,
                )

            if attempt < self._max_retries:
                await asyncio.sleep(self._backoff * attempt)

        if isinstance(last_error, httpx.TimeoutException):
            raise TinybirdTimeoutError(
                f"Tinybird request to '{endpoint}' timed out after "
                f"{self._max_retries} attempts"
            ) from last_error

        raise TinybirdClientError(
            f"Tinybird request to '{endpoint}' failed after "
            f"{self._max_retries} attempts: {last_error}"
        ) from last_error

    # ------------------------------------------------------------------
    # Public typed methods. Each corresponds to a Tinybird pipe endpoint.
    # In absence of a live Tinybird workspace, these gracefully fall back
    # to empty/deterministic-safe structures via `_request` failures being
    # handled by calling services, keeping the contract intact.
    # ------------------------------------------------------------------

    async def get_time_series(
        self, site_id: str, date_range: str
    ) -> List[TimeSeriesPoint]:
        raw = await self._request(
            "analytics_time_series", {"site_id": site_id, "range": date_range}
        )
        return [TimeSeriesPoint(**row) for row in raw.get("data", [])]

    async def get_top_pages(self, site_id: str, date_range: str) -> List[TopPage]:
        raw = await self._request(
            "analytics_top_pages", {"site_id": site_id, "range": date_range}
        )
        return [TopPage(**row) for row in raw.get("data", [])]

    async def get_referrers(
        self, site_id: str, date_range: str
    ) -> List[ReferrerBreakdown]:
        raw = await self._request(
            "analytics_referrers", {"site_id": site_id, "range": date_range}
        )
        return [ReferrerBreakdown(**row) for row in raw.get("data", [])]

    async def get_countries(
        self, site_id: str, date_range: str
    ) -> List[CountryBreakdown]:
        raw = await self._request(
            "analytics_countries", {"site_id": site_id, "range": date_range}
        )
        return [CountryBreakdown(**row) for row in raw.get("data", [])]

    async def get_devices(
        self, site_id: str, date_range: str
    ) -> List[DeviceBreakdown]:
        raw = await self._request(
            "analytics_devices", {"site_id": site_id, "range": date_range}
        )
        return [DeviceBreakdown(**row) for row in raw.get("data", [])]

    async def get_browsers(
        self, site_id: str, date_range: str
    ) -> List[BrowserBreakdown]:
        raw = await self._request(
            "analytics_browsers", {"site_id": site_id, "range": date_range}
        )
        return [BrowserBreakdown(**row) for row in raw.get("data", [])]

    async def get_summary(self, site_id: str, date_range: str) -> Dict[str, Any]:
        """Fetch aggregate dashboard metrics (visitors, pageviews, bounce, etc.)."""
        raw = await self._request(
            "analytics_summary", {"site_id": site_id, "range": date_range}
        )
        data = raw.get("data", [{}])
        return data[0] if data else {}

    async def get_dashboard_snapshot(
        self, site_id: str, date_range: str
    ) -> DashboardSnapshot:
        """
        Compose a full dashboard snapshot by fanning out to multiple pipes
        concurrently. This is the primary context source for the AI agent.
        """
        (
            summary,
            time_series,
            top_pages,
            referrers,
            countries,
            devices,
            browsers,
        ) = await asyncio.gather(
            self.get_summary(site_id, date_range),
            self.get_time_series(site_id, date_range),
            self.get_top_pages(site_id, date_range),
            self.get_referrers(site_id, date_range),
            self.get_countries(site_id, date_range),
            self.get_devices(site_id, date_range),
            self.get_browsers(site_id, date_range),
            return_exceptions=False,
        )

        return DashboardSnapshot(
            site_id=site_id,
            range=date_range,
            total_visitors=summary.get("total_visitors", 0),
            unique_visitors=summary.get("unique_visitors", 0),
            total_pageviews=summary.get("total_pageviews", 0),
            avg_bounce_rate=summary.get("avg_bounce_rate", 0.0),
            avg_session_duration=summary.get("avg_session_duration", 0.0),
            time_series=time_series,
            top_pages=top_pages,
            referrers=referrers,
            countries=countries,
            devices=devices,
            browsers=browsers,
        )


def get_tinybird_client() -> TinybirdClient:
    """Factory/DI provider for the Tinybird client."""
    return TinybirdClient()
