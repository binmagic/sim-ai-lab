from __future__ import annotations

from typing import Any

from app.agents.base import (
    Action,
    AgentProfile,
    BaseAgent,
    Reflection,
)


class F2PAgent(BaseAgent):
    """Free-to-play player agent (monthly_budget = 0).

    Decision logic: resource-sensitive, long-term planning, never spends.
    """

    def decide(self, state: dict[str, Any], context: dict[str, Any]) -> Action:
        # Never spend diamonds on gacha — save for guaranteed pulls
        if self.emotion.frustration > 0.8:
            return Action(type="quit", payload={"reason": "frustration_overflow"})
        if self.inventory.stamina > 0:
            return Action(type="battle", payload={"dungeon": "daily"})
        return Action(type="idle", payload={})

    def reflect(self, day_log: dict[str, Any]) -> Reflection:
        resource_ok = day_log.get("net_resource_gain", 0) > 0
        satisfaction = 0.6 if resource_ok else 0.3
        self.emotion.apply(
            {"frustration": 0.05 if not resource_ok else -0.02},
            reason="daily_resource_check",
        )
        retention_intent = max(0.1, 1.0 - self.emotion.frustration)
        reflection = Reflection(
            satisfaction=round(satisfaction, 2),
            retention_intent=round(retention_intent, 2),
            spending_intent=0.0,
            reason="资源充足继续坚持" if resource_ok else "资源不足，有点烦",
        )
        self.memory.daily_reflections.append(reflection.model_dump())
        return reflection

    def act(self, action: Action, world: dict[str, Any]) -> dict[str, Any]:
        return {
            "agent_id": self.id,
            "type": action.type,
            "payload": action.payload,
            "archetype": "f2p",
        }
