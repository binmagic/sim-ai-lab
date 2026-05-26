from __future__ import annotations

from typing import Any

import anthropic

from app.llm.base import BaseProvider
from app.core.config import settings


class ClaudeProvider(BaseProvider):
    """Anthropic Claude provider — used for design_review tasks."""

    def __init__(self) -> None:
        self._client = anthropic.AsyncAnthropic(api_key=settings.anthropic_api_key)
        self._model = "claude-sonnet-4-6"

    async def chat(self, messages: list[dict], **kwargs: Any) -> str:
        response = await self._client.messages.create(
            model=self._model,
            max_tokens=kwargs.get("max_tokens", 2048),
            messages=messages,
        )
        return response.content[0].text

    async def embedding(self, text: str) -> list[float]:
        raise NotImplementedError("Claude does not expose an embedding endpoint.")

    async def tool_call(
        self, messages: list[dict], tools: list[dict], **kwargs: Any
    ) -> dict:
        response = await self._client.messages.create(
            model=self._model,
            max_tokens=kwargs.get("max_tokens", 2048),
            tools=tools,
            messages=messages,
        )
        for block in response.content:
            if block.type == "tool_use":
                return {"name": block.name, "input": block.input}
        return {}
