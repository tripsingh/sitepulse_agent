"""
Response Generation Node.

Single responsibility: shape the raw tool result (plus any accumulated
errors) into the final `response_text` / `response_data` that the API
layer will serialize into the standard envelope.
"""

from __future__ import annotations

from app.agent.intents import Intent
from app.agent.state import AgentState
from app.config.logging_config import get_logger

logger = get_logger(__name__)


def _extract_text(intent: Intent, tool_result: dict) -> str:
    if intent == Intent.CHAT:
        return tool_result.get("answer", "")
    if intent == Intent.EXPLAIN:
        return tool_result.get("explanation", "")
    if intent == Intent.INSIGHTS:
        return tool_result.get("narrative", "")
    if intent == Intent.FORECAST:
        return tool_result.get("narrative", "")
    if intent == Intent.ANOMALY:
        return tool_result.get("narrative", "")
    if intent == Intent.RECOMMENDATION:
        return tool_result.get("narrative", "")
    return ""


async def response_generation_node(state: AgentState) -> AgentState:
    intent = state.get("intent", Intent.CHAT)
    tool_result = state.get("tool_result", {})
    errors = state.get("errors", [])

    response_text = _extract_text(intent, tool_result)
    if not response_text and errors:
        response_text = (
            "I couldn't fully complete this request due to an upstream error. "
            "Please try again shortly."
        )
        logger.warning("Response generation encountered errors: %s", errors)
    elif not response_text:
        response_text = "No response could be generated for this request."

    state["response_text"] = response_text
    state["response_data"] = tool_result
    return state
