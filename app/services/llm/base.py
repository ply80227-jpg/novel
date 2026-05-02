from abc import ABC, abstractmethod
from typing import Any

from app.schemas.llm import LLMGenerateResponse


class BaseLLMClient(ABC):
    @abstractmethod
    async def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.7,
        max_tokens: int = 2000,
        response_format: dict[str, Any] | None = None,
    ) -> LLMGenerateResponse:
        raise NotImplementedError
