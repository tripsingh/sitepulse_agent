"""
Thin wrapper around the chat LLM used by the Analytics Agent.

Kept separate from LangGraph nodes so the underlying model/provider can be
swapped (e.g. OpenAI -> Anthropic) without touching agent logic.
"""

from __future__ import annotations

from typing import Optional

from langchain_openai import ChatOpenAI

from app.config.logging_config import get_logger
from app.config.settings import settings
from app.utils.exceptions import LLMError, LLMTimeoutError
from app.utils.retry import async_retry

logger = get_logger(__name__)


class LLMClient:
    """Wraps a LangChain chat model with retry/timeout/error handling."""

    def __init__(
        self,
        model_name: Optional[str] = None,
        temperature: Optional[float] = None,
        api_key: Optional[str] = None,
        timeout: Optional[int] = None,
    ) -> None:
        self._model = ChatOpenAI(
            model=model_name or settings.MODEL_NAME,
            temperature=temperature if temperature is not None else settings.LLM_TEMPERATURE,
            api_key=api_key or settings.OPENAI_API_KEY,
            timeout=timeout or settings.TIMEOUT,
        )

    @property
    def model(self) -> ChatOpenAI:
        return self._model

    @async_retry(exceptions=(Exception,), max_retries=settings.MAX_RETRIES)
    async def complete(self, system_prompt: str, user_prompt: str) -> str:
        """Run a single-turn completion and return plain text."""
        try:
            response = await self._model.ainvoke(
                [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ]
            )
            return response.content
        except TimeoutError as exc:
            raise LLMTimeoutError("LLM request timed out") from exc
        except Exception as exc:  # noqa: BLE001
            logger.error("LLM completion failed: %s", exc)
            raise LLMError(f"LLM completion failed: {exc}") from exc


_llm_client: Optional[LLMClient] = None


def get_llm_client() -> LLMClient:
    """Singleton accessor for the LLM client."""
    global _llm_client
    if _llm_client is None:
        _llm_client = LLMClient()
    return _llm_client
