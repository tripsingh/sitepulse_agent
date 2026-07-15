"""
Recommendation Tool.

Generates actionable recommendations based on analytics data. Candidate
generation is rule-based initially (easy to extend/replace) and the LLM is
used only to add grounded, human-readable rationale to each candidate.
"""

from __future__ import annotations

import json
from typing import Any, Dict, List

from app.config.logging_config import get_logger
from app.llm.llm_client import LLMClient, get_llm_client
from app.llm.prompts.recommendations_prompt import (
    RECOMMENDATIONS_SYSTEM_PROMPT,
    build_recommendations_user_prompt,
)
from app.models.analytics import Recommendation
from app.utils.exceptions import ToolExecutionError

logger = get_logger(__name__)


class RecommendationTool:
    """Rule-based recommendation engine, LLM-enriched."""

    name = "recommendation_tool"

    BOUNCE_RATE_HIGH_THRESHOLD = 60.0
    MOBILE_SHARE_HIGH_THRESHOLD = 60.0

    def __init__(self, llm_client: LLMClient | None = None) -> None:
        self._llm = llm_client or get_llm_client()

    def _generate_candidates(self, context: Dict[str, Any]) -> List[Recommendation]:
        candidates: List[Recommendation] = []

        avg_bounce_rate = context.get("avg_bounce_rate", 0.0)
        if avg_bounce_rate and avg_bounce_rate >= self.BOUNCE_RATE_HIGH_THRESHOLD:
            candidates.append(
                Recommendation(
                    title="Reduce overall bounce rate",
                    description=(
                        "Review above-the-fold content and page load speed on your "
                        "highest-traffic pages to reduce bounce rate."
                    ),
                    category="content",
                    priority="high",
                    rationale=f"Average bounce rate is {avg_bounce_rate:.1f}%.",
                )
            )

        top_pages = context.get("top_pages", [])
        if top_pages:
            worst = max(top_pages, key=lambda p: p.get("bounce_rate", 0))
            if worst.get("bounce_rate", 0) >= self.BOUNCE_RATE_HIGH_THRESHOLD:
                candidates.append(
                    Recommendation(
                        title=f"Optimize '{worst.get('path', '/')}'",
                        description=(
                            "This page has an outsized bounce rate relative to your "
                            "site average. Consider improving its content relevance, "
                            "load time, or calls to action."
                        ),
                        category="content",
                        priority="high",
                        rationale=(
                            f"'{worst.get('path')}' has a bounce rate of "
                            f"{worst.get('bounce_rate', 0):.1f}%."
                        ),
                    )
                )

        devices = context.get("devices", [])
        if devices:
            mobile = next(
                (d for d in devices if d.get("device", "").lower() == "mobile"), None
            )
            if mobile and mobile.get("percentage", 0) >= self.MOBILE_SHARE_HIGH_THRESHOLD:
                candidates.append(
                    Recommendation(
                        title="Optimize mobile experience",
                        description=(
                            "The majority of your visitors are on mobile. Audit mobile "
                            "page speed, tap targets, and responsive layout."
                        ),
                        category="mobile",
                        priority="high",
                        rationale=f"Mobile traffic share is {mobile.get('percentage', 0):.0f}%.",
                    )
                )

        referrers = context.get("referrers", [])
        organic = next(
            (r for r in referrers if "organic" in r.get("source", "").lower()), None
        )
        if organic and organic.get("percentage", 0) < 20:
            candidates.append(
                Recommendation(
                    title="Increase content publishing",
                    description=(
                        "Organic search is a small share of your traffic. Publishing "
                        "more SEO-oriented content could diversify acquisition."
                    ),
                    category="content",
                    priority="medium",
                    rationale=f"Organic search is only {organic.get('percentage', 0):.0f}% of traffic.",
                )
            )

        if not candidates:
            candidates.append(
                Recommendation(
                    title="Maintain current performance",
                    description=(
                        "No major issues detected in this period. Continue monitoring "
                        "key metrics for early signals."
                    ),
                    category="general",
                    priority="low",
                    rationale="No metric crossed a concerning threshold in this period.",
                )
            )

        return candidates

    async def run(self, context: Dict[str, Any], date_range: str) -> Dict[str, Any]:
        try:
            candidates = self._generate_candidates(context)
            candidates_json = json.dumps([c.model_dump() for c in candidates], default=str)

            narrative = await self._llm.complete(
                system_prompt=RECOMMENDATIONS_SYSTEM_PROMPT,
                user_prompt=build_recommendations_user_prompt(
                    date_range=date_range,
                    context_json=json.dumps(context, default=str),
                    candidates_json=candidates_json,
                ),
            )

            return {
                "recommendations": [c.model_dump() for c in candidates],
                "narrative": narrative,
            }
        except Exception as exc:  # noqa: BLE001
            logger.error("RecommendationTool failed: %s", exc)
            raise ToolExecutionError(f"Failed to generate recommendations: {exc}") from exc


def get_recommendation_tool() -> RecommendationTool:
    return RecommendationTool()
