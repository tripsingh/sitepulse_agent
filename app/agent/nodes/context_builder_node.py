"""
Context Builder Node.

Single responsibility: fetch and assemble the analytics context (via the
Tinybird Tool) that downstream tools and the LLM will reason over. All
Tinybird access happens here so tools stay pure and testable.
"""

from __future__ import annotations

from app.agent.state import AgentState
from app.agent.tools.tinybird_tool import get_tinybird_tool
from app.config.logging_config import get_logger

logger = get_logger(__name__)


async def context_builder_node(state: AgentState) -> AgentState:
    site_id = state["site_id"]
    date_range = state.get("date_range", "last_7d")

    tinybird_tool = get_tinybird_tool()
    errors = state.get("errors", [])

    try:
        context = await tinybird_tool.run(site_id=site_id, date_range=date_range)
        state["context"] = context
    except Exception as exc:  # noqa: BLE001
        logger.error("Context Builder Node failed: %s", exc)
        errors.append(f"context_builder: {exc}")
        state["context"] = {}

    state["errors"] = errors
    return state
