import asyncio
from collections.abc import Awaitable, Callable
from typing import TypeVar

T = TypeVar("T")


async def retry_async(fn: Callable[[], Awaitable[T]], retries: int = 2, delay: float = 0.5) -> T:
    last_error: Exception | None = None
    for attempt in range(retries + 1):
        try:
            return await fn()
        except Exception as exc:  # pragma: no cover
            last_error = exc
            if attempt == retries:
                raise
            await asyncio.sleep(delay)
    assert last_error is not None
    raise last_error
