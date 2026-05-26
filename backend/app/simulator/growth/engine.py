from __future__ import annotations

from pydantic import BaseModel, Field
import numpy as np


class GrowthConfig(BaseModel):
    """Growth engine configuration."""

    max_level: int = Field(100, ge=1)
    exp_per_level: float = Field(1000.0, description="每级所需经验（基础值）")
    exp_scale: float = Field(1.1, description="经验曲线指数系数")
    power_per_level: float = Field(50.0, description="每级战力增量")


class GrowthResult(BaseModel):
    level: int
    total_exp: float
    combat_power: float
    days_to_max: float


class GrowthEngine:
    """Player growth curve simulator.

    Args:
        config: Growth parameters from YAML.
        rng: Seeded RNG injected from experiment runner.
    """

    def __init__(self, config: GrowthConfig, rng: np.random.Generator) -> None:
        self._config = config
        self._rng = rng

    def exp_required(self, level: int) -> float:
        """Return total EXP required to reach the given level from level 1."""
        return sum(
            self._config.exp_per_level * (self._config.exp_scale ** i)
            for i in range(level - 1)
        )

    def combat_power(self, level: int) -> float:
        """Return combat power at the given level."""
        return level * self._config.power_per_level

    def simulate_growth(self, daily_exp: float) -> GrowthResult:
        """Estimate level, power, and days-to-max for a given daily EXP rate.

        Args:
            daily_exp: Average EXP gained per day.

        Returns:
            GrowthResult with projected level and days to max level.
        """
        total_exp_needed = self.exp_required(self._config.max_level)
        days_to_max = total_exp_needed / (daily_exp + 1e-9)
        # Estimate current level after 30 days
        exp_30d = daily_exp * 30
        level = 1
        for lv in range(1, self._config.max_level + 1):
            if self.exp_required(lv) <= exp_30d:
                level = lv
            else:
                break

        return GrowthResult(
            level=level,
            total_exp=round(exp_30d, 2),
            combat_power=round(self.combat_power(level), 2),
            days_to_max=round(days_to_max, 1),
        )
