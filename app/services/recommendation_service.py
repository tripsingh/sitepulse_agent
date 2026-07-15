"""RecommendationService: business logic for the Recommendations capability."""

from __future__ import annotations

from typing import Any, Dict, Optional

from app.agent.analytics_agent import AnalyticsAgent, get_analytics_agent
from app.agent.intents import Intent


class RecommendationService:
    def __init__(self, agent: Optional[AnalyticsAgent] = None) -> None:
        self._agent = agent or get_analytics_agent()

    async def generate_recommendations(self, site_id: str, date_range: str) -> Dict[str, Any]:
        state = await self._agent.ainvoke(
            site_id=site_id,
            date_range=date_range,
            query="Generate recommendations",
            intent=Intent.RECOMMENDATION,
        )
        return {
            "message": state.get("response_text", ""),
            "data": state.get("response_data", {}),
            "errors": state.get("errors", []),
        }


def get_recommendation_service() -> RecommendationService:
    return RecommendationService()
