from __future__ import annotations

from typing import Any

from app.agents.base import (
    Action,
    AgentProfile,
    BaseAgent,
    Reflection,
)


class WhaleAgent(BaseAgent):
    """High-spending player agent (monthly_budget ~5000).

    Decision logic: always prioritises power and collection.
    LLM is called for should_pull_banner() and daily_reflection().
    """

    def decide(self, state: dict[str, Any], context: dict[str, Any]) -> Action:
        # Rule engine: 90% of decisions
        if self.inventory.diamonds >= 3000 and context.get("banner_tier") == "T0":
            return Action(type="gacha", payload={"banner": context.get("banner_id")})
        if self.progress.combat_power < context.get("meta_power", 0) * 0.9:
            return Action(type="upgrade", payload={"target": "equipment"})
        return Action(type="battle", payload={"dungeon": "daily"})

    def reflect(self, day_log: dict[str, Any]) -> Reflection:
        satisfaction = min(1.0, day_log.get("progress_rate", 0.5) + 0.2)
        retention_intent = 0.9 if satisfaction > 0.5 else 0.6
        spending_intent = 0.8 if self.inventory.diamonds < 1000 else 0.4
        reflection = Reflection(
            satisfaction=round(satisfaction, 2),
            retention_intent=round(retention_intent, 2),
            spending_intent=round(spending_intent, 2),
            reason="今日战力提升，体验良好",
        )
        self.memory.daily_reflections.append(reflection.model_dump())
        return reflection

    def act(self, action: Action, world: dict[str, Any]) -> dict[str, Any]:
        return {
            "agent_id": self.id,
            "type": action.type,
            "payload": action.payload,
            "archetype": "whale",
        }
