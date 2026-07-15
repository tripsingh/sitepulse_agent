"""Generic async retry helper used across clients/services."""

from __future__ import annotations

import asyncio
import functools
from typing import Any, Callable, Tuple, Type, TypeVar

from app.config.logging_config import get_logger

logger = get_logger(__name__)

F = TypeVar("F", bound=Callable[..., Any])


def async_retry(
    exceptions: Tuple[Type[Exception], ...] = (Exception,),
    max_retries: int = 3,
    backoff_seconds: float = 0.5,
) -> Callable[[F], F]:
    """Retry an async function on the given exceptions with linear backoff."""

    def decorator(func: F) -> F:
        @functools.wraps(func)
        async def wrapper(*args: Any, **kwargs: Any) -> Any:
            last_exc: Exception | None = None
            for attempt in range(1, max_retries + 1):
                try:
                    return await func(*args, **kwargs)
                except exceptions as exc:  # noqa: PERF203
                    last_exc = exc
                    logger.warning(
                        "%s failed (attempt %s/%s): %s",
                        func.__name__,
                        attempt,
                        max_retries,
                        exc,
                    )
                    if attempt < max_retries:
                        await asyncio.sleep(backoff_seconds * attempt)
            assert last_exc is not None
            raise last_exc

        return wrapper  # type: ignore[return-value]

    return decorator
