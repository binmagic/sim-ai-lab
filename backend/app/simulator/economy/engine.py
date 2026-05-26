from __future__ import annotations

from pydantic import BaseModel, Field
import numpy as np


class EconomyConfig(BaseModel):
    """Economy engine configuration — loaded from configs/economy/*.yaml."""

    daily_gold_source: int = Field(..., description="每日基础金币产出")
    sink_ratio: float = Field(..., ge=0.0, le=1.0, description="消耗比例阈值")
    inflation_threshold: float = Field(0.2, description="通胀告警阈值（净产出/总量）")


class EconomyResult(BaseModel):
    day: int
    gold_income: float
    gold_cost: float
    inflation_rate: float
    net_output: float


class EconomyEngine:
    """Source/sink economy model.

    Args:
        config: Economy parameters from YAML.
        rng: Seeded RNG — must be injected, never use global random.
    """

    def __init__(self, config: EconomyConfig, rng: np.random.Generator) -> None:
        self._config = config
        self._rng = rng

    def step(self, day: int, agent_count: int) -> EconomyResult:
        """Simulate one day of economy for the given agent population.

        Args:
            day: Current simulation day (1-indexed).
            agent_count: Number of active agents.

        Returns:
            EconomyResult with income, cost, and inflation metrics.
        """
        noise = self._rng.normal(1.0, 0.05)
        gold_income = self._config.daily_gold_source * agent_count * noise
        gold_cost = gold_income * self._config.sink_ratio
        net_output = gold_income - gold_cost
        inflation_rate = net_output / (gold_income + 1e-9)

        return EconomyResult(
            day=day,
            gold_income=round(gold_income, 2),
            gold_cost=round(gold_cost, 2),
            inflation_rate=round(inflation_rate, 4),
            net_output=round(net_output, 2),
        )
