"""
Intent Detection Node.

Single responsibility: determine which capability (chat, insights,
forecast, anomaly, recommendation, explain) the incoming request maps to.

Uses fast keyword heuristics first (cheap, deterministic) and only falls
back to the LLM for ambiguous free-text queries. Explicit endpoint calls
(e.g. GET /ai/forecast) set `intent` before the graph even runs, so this
node is a no-op passthrough in that case.
"""

from __future__ import annotations

from app.agent.intents import INTENT_KEYWORDS, Intent
from app.agent.state import AgentState
from app.config.logging_config import get_logger

logger = get_logger(__name__)


def _keyword_match(query: str) -> Intent | None:
    lowered = query.lower()
    for intent, keywords in INTENT_KEYWORDS.items():
        if any(keyword in lowered for keyword in keywords):
            return intent
    return None


async def intent_detection_node(state: AgentState) -> AgentState:
    """Populate `state['intent']` if not already explicitly provided."""
    if state.get("intent"):
        logger.debug("Intent already set explicitly: %s", state["intent"])
        return state

    query = state.get("query", "")
    matched = _keyword_match(query)
    intent = matched or Intent.CHAT

    logger.info("Detected intent '%s' for query: %s", intent, query)
    state["intent"] = intent
    return state
