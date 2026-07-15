"""
Anomaly Tool.

Detects traffic spikes, drops, and unusual behaviour. Detection logic is
abstracted behind a strategy interface (statistical thresholds now, ML
models later) so the tool's public contract stays stable.
"""

from __future__ import annotations

import json
from abc import ABC, abstractmethod
from statistics import mean, pstdev
from typing import Any, Dict, List

from app.config.logging_config import get_logger
from app.llm.llm_client import LLMClient, get_llm_client
from app.llm.prompts.anomaly_prompt import (
    ANOMALY_SYSTEM_PROMPT,
    build_anomaly_user_prompt,
)
from app.models.analytics import AnomalyEvent, TimeSeriesPoint
from app.utils.exceptions import ToolExecutionError

logger = get_logger(__name__)


class AnomalyDetectionStrategy(ABC):
    @abstractmethod
    def detect(self, time_series: List[TimeSeriesPoint]) -> List[AnomalyEvent]:
        raise NotImplementedError


class ZScoreThresholdStrategy(AnomalyDetectionStrategy):
    """
    Flags points whose visitor count deviates from the series mean by more
    than `z_threshold` standard deviations. A simple, dependency-free
    baseline; swap in an ML-based detector later without changing callers.
    """

    def __init__(self, z_threshold: float = 2.0) -> None:
        self._z_threshold = z_threshold

    def detect(self, time_series: List[TimeSeriesPoint]) -> List[AnomalyEvent]:
        if len(time_series) < 3:
            return []

        values = [p.visitors for p in time_series]
        avg = mean(values)
        std_dev = pstdev(values)

        if std_dev == 0:
            return []

        anomalies: List[AnomalyEvent] = []
        for point in time_series:
            z_score = (point.visitors - avg) / std_dev
            if abs(z_score) >= self._z_threshold:
                deviation_pct = ((point.visitors - avg) / avg * 100) if avg else 0.0
                severity = "high" if abs(z_score) >= 3 else "medium"
                direction = "spike" if z_score > 0 else "drop"
                confidence = min(abs(z_score) / 4.0, 1.0)

                anomalies.append(
                    AnomalyEvent(
                        metric="visitors",
                        timestamp=point.timestamp,
                        observed_value=point.visitors,
                        expected_value=round(avg, 2),
                        deviation_percentage=round(deviation_pct, 2),
                        severity=severity,
                        confidence=round(confidence, 2),
                        description=(
                            f"Traffic {direction} detected: {point.visitors} visitors vs "
                            f"expected ~{avg:.0f} (z={z_score:.2f})"
                        ),
                    )
                )
        return sorted(anomalies, key=lambda a: a.confidence, reverse=True)


class AnomalyTool:
    """Detects anomalies and generates a narrative explanation."""

    name = "anomaly_tool"

    def __init__(
        self,
        strategy: AnomalyDetectionStrategy | None = None,
        llm_client: LLMClient | None = None,
    ) -> None:
        self._strategy = strategy or ZScoreThresholdStrategy()
        self._llm = llm_client or get_llm_client()

    async def run(self, context: Dict[str, Any], date_range: str) -> Dict[str, Any]:
        try:
            raw_series = context.get("time_series", [])
            time_series = [TimeSeriesPoint(**p) for p in raw_series]
            anomalies = self._strategy.detect(time_series)

            narrative = ""
            if anomalies:
                narrative = await self._llm.complete(
                    system_prompt=ANOMALY_SYSTEM_PROMPT,
                    user_prompt=build_anomaly_user_prompt(
                        date_range=date_range,
                        anomalies_json=json.dumps(
                            [a.model_dump() for a in anomalies], default=str
                        ),
                    ),
                )
            else:
                narrative = "No significant anomalies were detected in this period."

            return {
                "anomalies": [a.model_dump() for a in anomalies],
                "narrative": narrative,
                "algorithm": self._strategy.__class__.__name__,
            }
        except Exception as exc:  # noqa: BLE001
            logger.error("AnomalyTool failed: %s", exc)
            raise ToolExecutionError(f"Failed to detect anomalies: {exc}") from exc


def get_anomaly_tool() -> AnomalyTool:
    return AnomalyTool()
