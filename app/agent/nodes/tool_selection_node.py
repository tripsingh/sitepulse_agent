"""
Tool Selection Node.

Single responsibility: map the detected intent to the concrete tool name
that the Execute Tool node should invoke. Kept separate from intent
detection so routing logic (e.g. future A/B tool variants) can evolve
independently of intent classification.
"""

from __future__ import annotations

from app.agent.intents import Intent
from app.agent.state import AgentState
from app.config.logging_config import get_logger

logger = get_logger(__name__)

INTENT_TO_TOOL = {
    Intent.CHAT: "chat_tool",
    Intent.INSIGHTS: "insights_tool",
    Intent.FORECAST: "forecast_tool",
    Intent.ANOMALY: "anomaly_tool",
    Intent.RECOMMENDATION: "recommendation_tool",
    Intent.EXPLAIN: "chat_tool",  # chat_tool.run_explain handles this
}


async def tool_selection_node(state: AgentState) -> AgentState:
    intent = state.get("intent", Intent.CHAT)
    tool_name = INTENT_TO_TOOL.get(intent, "chat_tool")

    logger.info("Selected tool '%s' for intent '%s'", tool_name, intent)
    state["selected_tool"] = tool_name
    return state
