"""
Analytics Agent facade.

Thin, stable entrypoint used by the service layer. Hides the LangGraph
implementation detail (graph construction, state shape) behind a simple
`ainvoke(...)` method.
"""

from __future__ import annotations

from typing import Any, Dict, Optional

from app.agent.graph.analytics_graph import get_analytics_graph
from app.agent.intents import Intent
from app.agent.state import AgentState
from app.config.logging_config import get_logger

logger = get_logger(__name__)


class AnalyticsAgent:
    """The single Analytics Agent for SitePulse."""

    def __init__(self) -> None:
        self._graph = get_analytics_graph()

    async def ainvoke(
        self,
        site_id: str,
        date_range: str,
        query: str = "",
        intent: Optional[Intent] = None,
        extra_params: Optional[Dict[str, Any]] = None,
        conversation_id: Optional[str] = None,
    ) -> AgentState:
        """
        Run the Analytics Agent graph end-to-end.

        `intent` may be supplied explicitly by endpoint-specific services
        (e.g. GET /ai/forecast always sets Intent.FORECAST); when omitted,
        the graph's Intent Detection Node classifies free-text `query`.
        """
        initial_state: AgentState = {
            "site_id": site_id,
            "date_range": date_range,
            "query": query,
            "conversation_id": conversation_id,
            "extra_params": extra_params or {},
            "errors": [],
        }
        if intent is not None:
            initial_state["intent"] = intent

        logger.info(
            "Invoking Analytics Agent | site_id=%s range=%s intent=%s",
            site_id,
            date_range,
            intent,
        )

        result_state: AgentState = await self._graph.ainvoke(initial_state)
        return result_state


_agent: Optional[AnalyticsAgent] = None


def get_analytics_agent() -> AnalyticsAgent:
    """Singleton accessor for the Analytics Agent."""
    global _agent
    if _agent is None:
        _agent = AnalyticsAgent()
    return _agent
