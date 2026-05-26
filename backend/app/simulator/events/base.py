from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class Event:
    """Base class for all simulation events."""

    timestamp: int  # game day
    payload: dict[str, Any] = field(default_factory=dict)


@dataclass
class ResourceEvent(Event):
    """Gold / diamond gain or spend."""

    resource: str = "gold"
    delta: float = 0.0


@dataclass
class BuildingEvent(Event):
    """Building upgrade or unlock."""

    building_id: str = ""
    new_level: int = 0


@dataclass
class BattleEvent(Event):
    """Battle outcome."""

    win: bool = False
    resource_gain: float = 0.0


@dataclass
class GachaEvent(Event):
    """Gacha pull."""

    pulls: int = 0
    hit_pity: bool = False


@dataclass
class ActivityEvent(Event):
    """Activity start or end."""

    activity_id: str = ""
    started: bool = True
