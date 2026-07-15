"""Supported intents the Analytics Agent can route to."""

from enum import Enum


class Intent(str, Enum):
    CHAT = "chat"
    INSIGHTS = "insights"
    FORECAST = "forecast"
    ANOMALY = "anomaly"
    RECOMMENDATION = "recommendation"
    EXPLAIN = "explain"


INTENT_KEYWORDS: dict[Intent, list[str]] = {
    Intent.FORECAST: ["forecast", "predict", "next week", "next month", "tomorrow", "will traffic"],
    Intent.ANOMALY: ["anomaly", "anomalies", "spike", "drop", "unusual", "weird", "strange"],
    Intent.INSIGHTS: ["insight", "insights", "summary", "summarize", "overview"],
    Intent.RECOMMENDATION: ["recommend", "recommendation", "improve", "optimize", "suggestion"],
    Intent.EXPLAIN: ["why did", "why is", "explain", "what caused", "reason for"],
}
