"""
Execute Tool Node.

Single responsibility: invoke whichever tool was chosen by the Tool
Selection Node, passing it the context assembled by the Context Builder
Node, and store the raw tool result on state.

Adding a new capability later means: add a new Tool class, register it in
`TOOL_REGISTRY`, map an Intent to it in `tool_selection_node`, and nothing
else in the graph needs to change.
"""

from __future__ import annotations

from typing import Any, Awaitable, Callable, Dict

from app.agent.intents import Intent
from app.agent.state import AgentState
from app.agent.tools.anomaly_tool import get_anomaly_tool
from app.agent.tools.chat_tool import get_chat_tool
from app.agent.tools.forecast_tool import get_forecast_tool
from app.agent.tools.insights_tool import get_insights_tool
from app.agent.tools.recommendation_tool import get_recommendation_tool
from app.config.logging_config import get_logger
from app.utils.exceptions import ToolExecutionError

logger = get_logger(__name__)


async def _run_chat_or_explain(state: AgentState) -> Dict[str, Any]:
    chat_tool = get_chat_tool()
    if state.get("intent") == Intent.EXPLAIN:
        metric = state.get("extra_params", {}).get("metric", "traffic")
        return await chat_tool.run_explain(
            metric=metric,
            date_range=state.get("date_range", "last_7d"),
            context=state.get("context", {}),
        )
    return await chat_tool.run_chat(
        query=state.get("query", ""),
        date_range=state.get("date_range", "last_7d"),
        context=state.get("context", {}),
    )


async def _run_insights(state: AgentState) -> Dict[str, Any]:
    return await get_insights_tool().run(
        context=state.get("context", {}), date_range=state.get("date_range", "last_7d")
    )


async def _run_forecast(state: AgentState) -> Dict[str, Any]:
    horizon = state.get("extra_params", {}).get("horizon", "tomorrow")
    return await get_forecast_tool().run(context=state.get("context", {}), horizon=horizon)


async def _run_anomaly(state: AgentState) -> Dict[str, Any]:
    return await get_anomaly_tool().run(
        context=state.get("context", {}), date_range=state.get("date_range", "last_7d")
    )


async def _run_recommendation(state: AgentState) -> Dict[str, Any]:
    return await get_recommendation_tool().run(
        context=state.get("context", {}), date_range=state.get("date_range", "last_7d")
    )


TOOL_REGISTRY: Dict[str, Callable[[AgentState], Awaitable[Dict[str, Any]]]] = {
    "chat_tool": _run_chat_or_explain,
    "insights_tool": _run_insights,
    "forecast_tool": _run_forecast,
    "anomaly_tool": _run_anomaly,
    "recommendation_tool": _run_recommendation,
}


async def execute_tool_node(state: AgentState) -> AgentState:
    tool_name = state.get("selected_tool", "chat_tool")
    handler = TOOL_REGISTRY.get(tool_name)
    errors = state.get("errors", [])

    if handler is None:
        message = f"No handler registered for tool '{tool_name}'"
        logger.error(message)
        errors.append(message)
        state["tool_result"] = {}
        state["errors"] = errors
        return state

    try:
        result = await handler(state)
        state["tool_result"] = result
    except ToolExecutionError as exc:
        logger.error("Tool '%s' execution failed: %s", tool_name, exc)
        errors.append(str(exc))
        state["tool_result"] = {}
    except Exception as exc:  # noqa: BLE001
        logger.error("Unexpected error executing tool '%s': %s", tool_name, exc)
        errors.append(f"Unexpected error in {tool_name}: {exc}")
        state["tool_result"] = {}

    state["errors"] = errors
    return state
