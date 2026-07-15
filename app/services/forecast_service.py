"""ForecastService: business logic for the Forecast capability."""

from __future__ import annotations

from typing import Any, Dict, Optional

from app.agent.analytics_agent import AnalyticsAgent, get_analytics_agent
from app.agent.intents import Intent


class ForecastService:
    def __init__(self, agent: Optional[AnalyticsAgent] = None) -> None:
        self._agent = agent or get_analytics_agent()

    async def generate_forecast(
        self, site_id: str, date_range: str, horizon: str
    ) -> Dict[str, Any]:
        state = await self._agent.ainvoke(
            site_id=site_id,
            date_range=date_range,
            query=f"Forecast {horizon}",
            intent=Intent.FORECAST,
            extra_params={"horizon": horizon},
        )
        return {
            "message": state.get("response_text", ""),
            "data": state.get("response_data", {}),
            "errors": state.get("errors", []),
        }


def get_forecast_service() -> ForecastService:
    return ForecastService()
