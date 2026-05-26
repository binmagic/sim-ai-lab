from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from pydantic import BaseModel, Field


class EmotionState(BaseModel):
    satisfaction: float = Field(0.7, ge=0.0, le=1.0)
    frustration: float = Field(0.2, ge=0.0, le=1.0)
    motivation: float = Field(0.8, ge=0.0, le=1.0)
    excitement: float = Field(0.5, ge=0.0, le=1.0)

    def apply(self, delta: dict[str, float], reason: str) -> None:
        """Update emotion fields by delta. All values clamped to [0, 1]."""
        for field, change in delta.items():
            current = getattr(self, field, None)
            if current is not None:
                setattr(self, field, float(max(0.0, min(1.0, current + change))))


class AgentProfile(BaseModel):
    archetype: str
    monthly_budget: float = 0.0
    resource_sensitivity: float = 0.5
    quit_threshold: float = 0.5
    gacha_desire: float = 0.4
    competitiveness: float = 0.5
    meta_focus: float = 0.5
    collection_interest: float = 0.5
    guild_dependency: float = 0.3
    community_activity: float = 0.3


class AgentMemory(BaseModel):
    important_events: list[str] = Field(default_factory=list)
    social_events: list[str] = Field(default_factory=list)
    spending_history: list[dict[str, Any]] = Field(default_factory=list)
    daily_reflections: list[dict[str, Any]] = Field(default_factory=list)


class Inventory(BaseModel):
    gold: int = 0
    diamonds: int = 0
    stamina: int = 0
    items: dict[str, int] = Field(default_factory=dict)


class ProgressState(BaseModel):
    level: int = 1
    combat_power: float = 0.0
    main_quest_day: int = 0
    graduation_progress: float = 0.0


class Action(BaseModel):
    type: str  # gacha | upgrade | battle | social | quit | idle
    payload: dict[str, Any] = Field(default_factory=dict)


class Reflection(BaseModel):
    satisfaction: float
    retention_intent: float
    spending_intent: float
    reason: str = Field(..., max_length=60)


class BaseAgent(ABC):
    """Abstract base for all player agents.

    Subclasses implement decide(), reflect(), and act().
    Agents must NOT directly mutate Simulator state — return Action instead.
    """

    def __init__(
        self,
        agent_id: str,
        profile: AgentProfile,
        memory: AgentMemory | None = None,
    ) -> None:
        self.id = agent_id
        self.profile = profile
        self.memory = memory or AgentMemory()
        self.emotion = EmotionState()
        self.inventory = Inventory()
        self.progress = ProgressState()
        self.social_graph_id: str = agent_id  # reference into social/graph.py

    @abstractmethod
    def decide(self, state: dict[str, Any], context: dict[str, Any]) -> Action:
        """Return the action for this tick based on current state and context.

        Args:
            state: Current world state snapshot.
            context: Additional context (community sentiment, events, etc.).

        Returns:
            Action to be executed by act().
        """

    @abstractmethod
    def reflect(self, day_log: dict[str, Any]) -> Reflection:
        """End-of-day reflection. Updates emotion and appends to memory.

        Args:
            day_log: Summary of the day's events and outcomes.

        Returns:
            Reflection with satisfaction, retention_intent, spending_intent.
        """

    @abstractmethod
    def act(self, action: Action, world: dict[str, Any]) -> dict[str, Any]:
        """Execute the action and return an event dict for the event bus.

        Args:
            action: The action decided by decide().
            world: Mutable world state reference (read-only for agents).

        Returns:
            Event dict to be published to simulator/events.py.
        """
