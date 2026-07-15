"""
Insights Tool.

Combines multiple analytics metrics into meaningful, human-readable
observations. Uses the LLM to synthesize the numbers already fetched by
the Tinybird Tool -- it never invents its own numbers.
"""

from __future__ import annotations

import json
from typing import Any, Dict, List

from app.config.logging_config import get_logger
from app.llm.llm_client import LLMClient, get_llm_client
from app.llm.prompts.insights_prompt import (
    INSIGHTS_SYSTEM_PROMPT,
    build_insights_user_prompt,
)
from app.utils.exceptions import ToolExecutionError

logger = get_logger(__name__)


class InsightsTool:
    """Generates natural-language insights from a dashboard snapshot."""

    name = "insights_tool"

    def __init__(self, llm_client: LLMClient | None = None) -> None:
        self._llm = llm_client or get_llm_client()

    @staticmethod
    def _rule_based_highlights(context: Dict[str, Any]) -> List[str]:
        """Deterministic fallback / seed highlights computed from raw data."""
        highlights: List[str] = []

        total_visitors = context.get("total_visitors", 0)
        unique_visitors = context.get("unique_visitors", 0)
        bounce_rate = context.get("avg_bounce_rate", 0.0)

        if total_visitors:
            highlights.append(f"Total visitors: {total_visitors}")
        if unique_visitors:
            highlights.append(f"Unique visitors: {unique_visitors}")
        if bounce_rate:
            highlights.append(f"Average bounce rate: {bounce_rate:.1f}%")

        devices = context.get("devices", [])
        if devices:
            top_device = max(devices, key=lambda d: d.get("percentage", 0))
            highlights.append(
                f"{top_device.get('device', 'Unknown')} accounts for "
                f"{top_device.get('percentage', 0):.0f}% of traffic"
            )

        referrers = context.get("referrers", [])
        if referrers:
            top_ref = max(referrers, key=lambda r: r.get("percentage", 0))
            highlights.append(
                f"{top_ref.get('source', 'Unknown')} is the top referrer at "
                f"{top_ref.get('percentage', 0):.0f}%"
            )

        top_pages = context.get("top_pages", [])
        if top_pages:
            worst_bounce = max(top_pages, key=lambda p: p.get("bounce_rate", 0))
            highlights.append(
                f"'{worst_bounce.get('path', '/')}' has the highest bounce rate "
                f"at {worst_bounce.get('bounce_rate', 0):.0f}%"
            )

        return highlights

    async def run(self, context: Dict[str, Any], date_range: str) -> Dict[str, Any]:
        try:
            highlights = self._rule_based_highlights(context)
            narrative = await self._llm.complete(
                system_prompt=INSIGHTS_SYSTEM_PROMPT,
                user_prompt=build_insights_user_prompt(
                    date_range=date_range, context_json=json.dumps(context, default=str)
                ),
            )
            return {"highlights": highlights, "narrative": narrative}
        except Exception as exc:  # noqa: BLE001
            logger.error("InsightsTool failed: %s", exc)
            raise ToolExecutionError(f"Failed to generate insights: {exc}") from exc


def get_insights_tool() -> InsightsTool:
    return InsightsTool()
