"""AnalyticsService: business logic for chat + explain capabilities."""

from __future__ import annotations

from typing import Any, Dict, Optional

from app.agent.analytics_agent import AnalyticsAgent, get_analytics_agent
from app.agent.intents import Intent
from app.config.logging_config import get_logger

logger = get_logger(__name__)


class AnalyticsService:
    def __init__(self, agent: Optional[AnalyticsAgent] = None) -> None:
        self._agent = agent or get_analytics_agent()

    async def chat(
        self,
        site_id: str,
        query: str,
        date_range: str,
        conversation_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        state = await self._agent.ainvoke(
            site_id=site_id,
            date_range=date_range,
            query=query,
            intent=None,  # let the graph classify the intent
            conversation_id=conversation_id,
        )
        return {
            "message": state.get("response_text", ""),
            "data": state.get("response_data", {}),
            "detected_intent": state.get("intent"),
            "errors": state.get("errors", []),
        }

    async def explain(self, site_id: str, metric: str, date_range: str) -> Dict[str, Any]:
        state = await self._agent.ainvoke(
            site_id=site_id,
            date_range=date_range,
            query=f"Explain {metric}",
            intent=Intent.EXPLAIN,
            extra_params={"metric": metric},
        )
        return {
            "message": state.get("response_text", ""),
            "data": state.get("response_data", {}),
            "errors": state.get("errors", []),
        }


def get_analytics_service() -> AnalyticsService:
    return AnalyticsService()
