"""
Forecast Tool.

Forecasts future traffic. The forecasting ALGORITHM is abstracted behind a
strategy interface so it can be swapped for Prophet (or any other model)
later without changing the tool's public contract or the LangGraph node
that calls it.
"""

from __future__ import annotations

import json
from abc import ABC, abstractmethod
from datetime import datetime, timedelta
from statistics import mean, pstdev
from typing import Any, Dict, List

from app.config.logging_config import get_logger
from app.llm.llm_client import LLMClient, get_llm_client
from app.llm.prompts.forecast_prompt import (
    FORECAST_SYSTEM_PROMPT,
    build_forecast_user_prompt,
)
from app.models.analytics import ForecastPoint, TimeSeriesPoint
from app.utils.exceptions import ToolExecutionError

logger = get_logger(__name__)

HORIZON_STEPS = {
    "tomorrow": 1,
    "next_week": 7,
    "next_month": 30,
}


class ForecastStrategy(ABC):
    """Abstract base for pluggable forecasting algorithms."""

    @abstractmethod
    def forecast(
        self, time_series: List[TimeSeriesPoint], steps: int
    ) -> List[ForecastPoint]:
        raise NotImplementedError


class SimpleMovingAverageStrategy(ForecastStrategy):
    """
    Naive baseline strategy: projects forward using the trailing average
    and standard deviation of the historical time series. Intended as a
    dependency-free default; replace with `ProphetForecastStrategy` (or
    similar) for production-grade forecasting without touching callers.
    """

    def forecast(
        self, time_series: List[TimeSeriesPoint], steps: int
    ) -> List[ForecastPoint]:
        if not time_series:
            return []

        values = [point.visitors for point in time_series]
        avg = mean(values)
        std_dev = pstdev(values) if len(values) > 1 else 0.0

        try:
            last_date = datetime.fromisoformat(time_series[-1].timestamp)
        except ValueError:
            last_date = datetime.utcnow()

        # Simple linear trend based on first-half vs second-half averages.
        midpoint = max(len(values) // 2, 1)
        first_half_avg = mean(values[:midpoint]) if values[:midpoint] else avg
        second_half_avg = mean(values[midpoint:]) if values[midpoint:] else avg
        trend_per_step = (second_half_avg - first_half_avg) / max(midpoint, 1)

        forecast_points: List[ForecastPoint] = []
        for step in range(1, steps + 1):
            predicted = max(avg + trend_per_step * step, 0)
            forecast_points.append(
                ForecastPoint(
                    timestamp=(last_date + timedelta(days=step)).isoformat(),
                    predicted_visitors=round(predicted, 2),
                    lower_bound=round(max(predicted - std_dev, 0), 2),
                    upper_bound=round(predicted + std_dev, 2),
                )
            )
        return forecast_points


class ForecastTool:
    """Generates a traffic forecast narrative backed by a pluggable strategy."""

    name = "forecast_tool"

    def __init__(
        self,
        strategy: ForecastStrategy | None = None,
        llm_client: LLMClient | None = None,
    ) -> None:
        self._strategy = strategy or SimpleMovingAverageStrategy()
        self._llm = llm_client or get_llm_client()

    async def run(self, context: Dict[str, Any], horizon: str) -> Dict[str, Any]:
        try:
            steps = HORIZON_STEPS.get(horizon, 1)
            raw_series = context.get("time_series", [])
            time_series = [TimeSeriesPoint(**p) for p in raw_series]

            forecast_points = self._strategy.forecast(time_series, steps)
            forecast_json = json.dumps(
                [p.model_dump() for p in forecast_points], default=str
            )

            narrative = await self._llm.complete(
                system_prompt=FORECAST_SYSTEM_PROMPT,
                user_prompt=build_forecast_user_prompt(
                    horizon=horizon, forecast_points_json=forecast_json
                ),
            )

            return {
                "horizon": horizon,
                "points": [p.model_dump() for p in forecast_points],
                "narrative": narrative,
                "algorithm": self._strategy.__class__.__name__,
            }
        except Exception as exc:  # noqa: BLE001
            logger.error("ForecastTool failed: %s", exc)
            raise ToolExecutionError(f"Failed to generate forecast: {exc}") from exc


def get_forecast_tool() -> ForecastTool:
    return ForecastTool()
