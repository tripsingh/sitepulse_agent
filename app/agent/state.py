"""Shared state object threaded through the LangGraph Analytics Agent."""

from __future__ import annotations

from typing import Any, Dict, List, Optional, TypedDict

from app.agent.intents import Intent


class AgentState(TypedDict, total=False):
    """
    Mutable state passed between LangGraph nodes.

    Each node reads what it needs and writes its output back into this
    dict. Keeping it a flat TypedDict makes the graph easy to extend:
    new tools just add new optional keys.
    """

    # --- Inputs ---
    site_id: str
    query: str
    date_range: str
    conversation_id: Optional[str]
    extra_params: Dict[str, Any]  # e.g. {"metric": "...", "horizon": "..."}

    # --- Intent detection ---
    intent: Intent

    # --- Context building ---
    context: Dict[str, Any]  # dashboard snapshot + derived context, JSON-able

    # --- Tool selection / execution ---
    selected_tool: str
    tool_result: Dict[str, Any]

    # --- Response generation ---
    response_text: str
    response_data: Dict[str, Any]

    # --- Bookkeeping ---
    errors: List[str]
