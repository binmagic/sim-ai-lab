from __future__ import annotations

import numpy as np

from app.simulator.context.simulation_context import SimulationContext
from app.simulator.core.base_engine import BaseEngine
from app.simulator.lifecycle.engine import LifecycleConfig, LifecycleEngine


class LifecycleEngineAdapter(BaseEngine):
    """Wraps LifecycleEngine to satisfy BaseEngine interface.

    Each tick:
    1. Per-player satisfaction decays slightly; retention_intent follows.
    2. Players with very low retention_intent churn (active=False, sticky).
    3. LifecycleEngine.classify() sets stage / content_completion / graduation_days.
    """

    def __init__(self, config: LifecycleConfig) -> None:
        self._config = config
        self._inner: LifecycleEngine | None = None

    def initialize(self, ctx: SimulationContext) -> None:
        self._inner = LifecycleEngine(self._config, ctx.rng)

    def update(self, ctx: SimulationContext) -> None:
        assert self._inner is not None
        decay = ctx.population.satisfaction_decay
        churn_base = ctx.population.churn_base_rate

        for player in ctx.players:
            if not player.active:
                continue

            # Satisfaction decays with small random fluctuation
            player.satisfaction = float(
                np.clip(
                    player.satisfaction - decay + ctx.rng.normal(0, 0.01),
                    0.0,
                    1.0,
                )
            )
            player.retention_intent = float(
                np.clip(
                    player.retention_intent
                    - churn_base
                    + ctx.rng.normal(0, 0.005),
                    0.0,
                    1.0,
                )
            )

            result = self._inner.classify(
                ctx.current_day,
                player.satisfaction,
                player.retention_intent,
            )
            player.stage = result.stage.value
            player.content_completion_rate = result.content_completion_rate
            player.graduation_days = result.graduation_days

            if player.stage == "churned":
                player.active = False

    def shutdown(self, ctx: SimulationContext) -> None:
        pass
