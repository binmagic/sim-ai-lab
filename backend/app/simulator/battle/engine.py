from __future__ import annotations

from pydantic import BaseModel, Field
import numpy as np


class BattleConfig(BaseModel):
    """Battle engine configuration."""

    base_win_rate: float = Field(0.5, ge=0.0, le=1.0)
    power_scale: float = Field(1.0, description="战力差对胜率的缩放系数")


class BattleResult(BaseModel):
    win_rate: float
    battle_time: float  # 单位：秒
    resource_gain: float


class BattleEngine:
    """Stateless battle simulator.

    Args:
        config: Battle parameters from YAML.
        rng: Seeded RNG injected from experiment runner.
    """

    def __init__(self, config: BattleConfig, rng: np.random.Generator) -> None:
        self._config = config
        self._rng = rng

    def simulate(
        self, player_power: float, enemy_power: float
    ) -> BattleResult:
        """Compute battle outcome for a single encounter.

        Args:
            player_power: Player's combat power.
            enemy_power: Enemy's combat power.

        Returns:
            BattleResult with win_rate, battle_time, and resource_gain.
        """
        power_ratio = player_power / (enemy_power + 1e-9)
        win_rate = float(
            np.clip(
                self._config.base_win_rate * power_ratio * self._config.power_scale,
                0.0,
                1.0,
            )
        )
        battle_time = float(self._rng.uniform(30, 120))
        resource_gain = float(self._rng.uniform(10, 50) * win_rate)

        return BattleResult(
            win_rate=round(win_rate, 4),
            battle_time=round(battle_time, 1),
            resource_gain=round(resource_gain, 2),
        )
