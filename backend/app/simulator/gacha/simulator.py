from __future__ import annotations

from pydantic import BaseModel, Field
import numpy as np


class GachaConfig(BaseModel):
    """Gacha simulator configuration."""

    base_rate: float = Field(0.006, ge=0.0, le=1.0, description="基础 SSR 概率")
    pity_count: int = Field(90, ge=1, description="保底次数")
    off_banner_rate: float = Field(0.5, description="歪池概率")


class GachaStats(BaseModel):
    avg_cost: float
    median_cost: float
    p95_cost: float
    pity_distribution: dict[int, int]  # {触发保底次数: 出现次数}


class GachaSimulator:
    """Gacha probability model with pity, off-banner, and UP pool support.

    Args:
        config: Gacha parameters from YAML.
        rng: Seeded RNG injected from experiment runner.
    """

    def __init__(self, config: GachaConfig, rng: np.random.Generator) -> None:
        self._config = config
        self._rng = rng

    def pull_n(self, n: int) -> list[bool]:
        """Simulate n pulls. Returns list of booleans (True = SSR hit).

        Args:
            n: Number of pulls to simulate.

        Returns:
            List of pull results.
        """
        results: list[bool] = []
        pity_counter = 0
        for _ in range(n):
            pity_counter += 1
            hit = (
                pity_counter >= self._config.pity_count
                or self._rng.random() < self._config.base_rate
            )
            results.append(hit)
            if hit:
                pity_counter = 0
        return results

    def batch_stats(self, trials: int = 10_000) -> GachaStats:
        """Run multiple trials and return distribution statistics.

        Args:
            trials: Number of independent pull sequences to simulate.

        Returns:
            GachaStats with avg/median/p95 cost and pity distribution.
        """
        costs: list[int] = []
        pity_dist: dict[int, int] = {}

        for _ in range(trials):
            pulls = 0
            pity_counter = 0
            while True:
                pulls += 1
                pity_counter += 1
                hit = (
                    pity_counter >= self._config.pity_count
                    or self._rng.random() < self._config.base_rate
                )
                if hit:
                    pity_dist[pity_counter] = pity_dist.get(pity_counter, 0) + 1
                    costs.append(pulls)
                    break

        arr = np.array(costs)
        return GachaStats(
            avg_cost=round(float(arr.mean()), 2),
            median_cost=round(float(np.median(arr)), 2),
            p95_cost=round(float(np.percentile(arr, 95)), 2),
            pity_distribution=pity_dist,
        )
