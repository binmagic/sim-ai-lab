from __future__ import annotations

from app.llm.base import BaseProvider


# Task → provider mapping (matches tech.md §九)
_ROUTING_TABLE: dict[str, str] = {
    "player_agent": "deepseek",
    "economy_analysis": "openai",
    "design_review": "claude",
    "community_analysis": "kimi",
    "social_agent": "minimax",
}


def get_provider(task: str) -> BaseProvider:
    """Return the appropriate LLM provider for a given task type."""
    provider_name = _ROUTING_TABLE.get(task, "deepseek")
    return _load_provider(provider_name)


def _load_provider(name: str) -> BaseProvider:
    if name == "claude":
        from app.llm.providers.claude.provider import ClaudeProvider
        return ClaudeProvider()
    if name == "openai":
        from app.llm.providers.openai.provider import OpenAIProvider
        return OpenAIProvider()
    if name == "deepseek":
        from app.llm.providers.deepseek.provider import DeepSeekProvider
        return DeepSeekProvider()
    if name == "kimi":
        from app.llm.providers.kimi.provider import KimiProvider
        return KimiProvider()
    if name == "minimax":
        from app.llm.providers.minimax.provider import MinimaxProvider
        return MinimaxProvider()
    if name == "glm":
        from app.llm.providers.glm.provider import GLMProvider
        return GLMProvider()
    raise ValueError(f"Unknown provider: {name}")
