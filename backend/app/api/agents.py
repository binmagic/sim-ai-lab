from __future__ import annotations

from fastapi import APIRouter

router = APIRouter()


@router.get("")
def list_agents() -> list[dict]:
    raise NotImplementedError


@router.get("/{agent_id}")
def get_agent(agent_id: str) -> dict:
    raise NotImplementedError
