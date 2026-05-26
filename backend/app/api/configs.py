from __future__ import annotations

from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter()


class ConfigCreate(BaseModel):
    name: str
    category: str  # economy | gacha | character | dungeon | event
    content: dict


@router.get("")
def list_configs() -> list[dict]:
    raise NotImplementedError


@router.post("")
def create_config(body: ConfigCreate) -> dict:
    raise NotImplementedError


@router.put("/{config_id}")
def update_config(config_id: str, body: ConfigCreate) -> dict:
    raise NotImplementedError


@router.delete("/{config_id}")
def delete_config(config_id: str) -> dict:
    raise NotImplementedError
