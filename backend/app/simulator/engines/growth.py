from __future__ import annotations

import numpy as np

from app.simulator.context.simulation_context import SimulationContext
from app.simulator.core.base_engine import BaseEngine
from app.simulator.growth.engine import GrowthConfig, GrowthEngine


class GrowthEngineAdapter(BaseEngine):
    """Wraps GrowthEngine to satisfy BaseEngine interface.

    Each tick, every active player gains exp (with per-player noise) and
    their level / combat_power / total_exp fields are updated from GrowthEngine.
    """

    def __init__(self, config: GrowthConfig) -> None:
        self._config = config
        self._inner: GrowthEngine | None = None

    def initialize(self, ctx: SimulationContext) -> None:
        self._inner = GrowthEngine(self._config, ctx.rng)

    def update(self, ctx: SimulationContext) -> None:
        assert self._inner is not None
        pop = ctx.population
        for player in ctx.active_players:
            # Per-player exp with deterministic noise seeded by player index
            noise = 1.0 + ctx.rng.normal(0, pop.exp_variance)
            daily_exp = max(pop.daily_exp_base * noise, 0.0)
            player.total_exp += daily_exp
            # Recompute level from accumulated exp
            level = 1
            for lv in range(1, self._config.max_level + 1):
                if self._inner.exp_required(lv) <= player.total_exp:
                    level = lv
                else:
                    break
            player.level = level
            player.power = self._inner.combat_power(level)

    def shutdown(self, ctx: SimulationContext) -> None:
        pass
