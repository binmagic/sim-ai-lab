from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any


class BaseProvider(ABC):
    """Abstract base for all LLM providers."""

    @abstractmethod
    async def chat(self, messages: list[dict], **kwargs: Any) -> str:
        """Send a chat request and return the assistant reply."""

    @abstractmethod
    async def embedding(self, text: str) -> list[float]:
        """Return a vector embedding for the given text."""

    @abstractmethod
    async def tool_call(
        self, messages: list[dict], tools: list[dict], **kwargs: Any
    ) -> dict:
        """Send a tool-use request and return the tool call result."""
