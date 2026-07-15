"""LLMService: generic completion service, usable outside the agent graph."""

from __future__ import annotations

from typing import Optional

from app.llm.llm_client import LLMClient, get_llm_client


class LLMService:
    def __init__(self, client: Optional[LLMClient] = None) -> None:
        self._client = client or get_llm_client()

    async def complete(self, system_prompt: str, user_prompt: str) -> str:
        return await self._client.complete(system_prompt, user_prompt)


def get_llm_service() -> LLMService:
    return LLMService()
