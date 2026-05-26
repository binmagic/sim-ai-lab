from __future__ import annotations

from fastapi import APIRouter

router = APIRouter()

SUPPORTED_PROVIDERS = ["openai", "claude", "kimi", "deepseek", "minimax", "glm"]


@router.get("")
def list_models() -> list[str]:
    return SUPPORTED_PROVIDERS
