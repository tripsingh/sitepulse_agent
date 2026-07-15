"""
Tinybird Tool.

Responsible for fetching analytics data (dashboard metrics, top pages,
visitors, referrers, countries, devices, browsers, time series, unique
visitors) via the dedicated Tinybird client. This is the only tool that
talks to Tinybird; all other tools consume its output.
"""

from __future__ import annotations

from typing import Any, Dict

from app.clients.tinybird_client import TinybirdClient, get_tinybird_client
from app.config.logging_config import get_logger
from app.models.analytics import DashboardSnapshot
from app.utils.exceptions import ToolExecutionError

logger = get_logger(__name__)


class TinybirdTool:
    """Fetches and shapes analytics data for downstream tools/nodes."""

    name = "tinybird_tool"

    def __init__(self, client: TinybirdClient | None = None) -> None:
        self._client = client or get_tinybird_client()

    async def get_dashboard_snapshot(
        self, site_id: str, date_range: str
    ) -> DashboardSnapshot:
        try:
            return await self._client.get_dashboard_snapshot(site_id, date_range)
        except Exception as exc:  # noqa: BLE001
            logger.error("TinybirdTool failed to fetch snapshot: %s", exc)
            raise ToolExecutionError(f"Failed to fetch analytics data: {exc}") from exc

    async def run(self, site_id: str, date_range: str) -> Dict[str, Any]:
        """Standard tool entrypoint returning a JSON-able dict."""
        snapshot = await self.get_dashboard_snapshot(site_id, date_range)
        return snapshot.model_dump()


def get_tinybird_tool() -> TinybirdTool:
    return TinybirdTool()
