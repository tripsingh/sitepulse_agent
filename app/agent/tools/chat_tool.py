"""
Chat Tool.

Handles free-form "Analytics Chat" questions and "Explain" requests by
grounding the LLM in the fetched analytics context. Used by the Execute
Tool node for the CHAT and EXPLAIN intents.
"""

from __future__ import annotations

import json
from typing import Any, Dict

from app.config.logging_config import get_logger
from app.llm.llm_client import LLMClient, get_llm_client
from app.llm.prompts.chat_prompt import CHAT_SYSTEM_PROMPT, build_chat_user_prompt
from app.llm.prompts.explain_prompt import (
    EXPLAIN_SYSTEM_PROMPT,
    build_explain_user_prompt,
)
from app.utils.exceptions import ToolExecutionError

logger = get_logger(__name__)


class ChatTool:
    """Answers analytics questions and explains metric movements."""

    name = "chat_tool"

    def __init__(self, llm_client: LLMClient | None = None) -> None:
        self._llm = llm_client or get_llm_client()

    async def run_chat(
        self, query: str, date_range: str, context: Dict[str, Any]
    ) -> Dict[str, Any]:
        try:
            answer = await self._llm.complete(
                system_prompt=CHAT_SYSTEM_PROMPT,
                user_prompt=build_chat_user_prompt(
                    query=query,
                    date_range=date_range,
                    context_json=json.dumps(context, default=str),
                ),
            )
            return {"answer": answer}
        except Exception as exc:  # noqa: BLE001
            logger.error("ChatTool.run_chat failed: %s", exc)
            raise ToolExecutionError(f"Failed to answer chat query: {exc}") from exc

    async def run_explain(
        self, metric: str, date_range: str, context: Dict[str, Any]
    ) -> Dict[str, Any]:
        try:
            explanation = await self._llm.complete(
                system_prompt=EXPLAIN_SYSTEM_PROMPT,
                user_prompt=build_explain_user_prompt(
                    metric=metric,
                    date_range=date_range,
                    context_json=json.dumps(context, default=str),
                ),
            )
            return {"metric": metric, "explanation": explanation}
        except Exception as exc:  # noqa: BLE001
            logger.error("ChatTool.run_explain failed: %s", exc)
            raise ToolExecutionError(f"Failed to explain metric: {exc}") from exc


def get_chat_tool() -> ChatTool:
    return ChatTool()
