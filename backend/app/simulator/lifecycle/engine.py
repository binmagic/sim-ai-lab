from __future__ import annotations

from enum import Enum

from pydantic import BaseModel, Field
import numpy as np


class LifecycleStage(str, Enum):
    NEWCOMER = "newcomer"
    GROWTH = "growth"
    STABLE = "stable"
    BURNOUT = "burnout"
    CHURNED = "churned"


class LifecycleConfig(BaseModel):
    """Lifecycle engine configuration."""

    newcomer_days: int = Field(7, description="新手期天数")
    growth_days: int = Field(30, description="成长期天数")
    stable_days: int = Field(90, description="稳定期天数")
    burnout_threshold: float = Field(0.3, description="倦怠触发阈值（满意度）")
    churn_threshold: float = Field(0.1, description="流失触发阈值（留存意愿）")


class LifecycleResult(BaseModel):
    stage: LifecycleStage
    day: int
    content_completion_rate: float
    graduation_days: float  # 预计毕业天数


class LifecycleEngine:
    """Player lifecycle stage classifier.

    Args:
        config: Lifecycle parameters from YAML.
        rng: Seeded RNG injected from experiment runner.
    """

    def __init__(self, config: LifecycleConfig, rng: np.random.Generator) -> None:
        self._config = config
        self._rng = rng

    def classify(
        self, day: int, satisfaction: float, retention_intent: float
    ) -> LifecycleResult:
        """Determine lifecycle stage based on day and agent emotional state.

        Args:
            day: Current simulation day.
            satisfaction: Agent satisfaction score [0, 1].
            retention_intent: Agent retention intent score [0, 1].

        Returns:
            LifecycleResult with stage and content metrics.
        """
        if retention_intent < self._config.churn_threshold:
            stage = LifecycleStage.CHURNED
        elif satisfaction < self._config.burnout_threshold:
            stage = LifecycleStage.BURNOUT
        elif day <= self._config.newcomer_days:
            stage = LifecycleStage.NEWCOMER
        elif day <= self._config.newcomer_days + self._config.growth_days:
            stage = LifecycleStage.GROWTH
        elif day <= self._config.newcomer_days + self._config.growth_days + self._config.stable_days:
            stage = LifecycleStage.STABLE
        else:
            stage = LifecycleStage.BURNOUT

        completion_rate = float(np.clip(day / 120.0, 0.0, 1.0))
        graduation_days = max(0.0, 120.0 - day)

        return LifecycleResult(
            stage=stage,
            day=day,
            content_completion_rate=round(completion_rate, 3),
            graduation_days=round(graduation_days, 1),
        )
