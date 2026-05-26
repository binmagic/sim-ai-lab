from __future__ import annotations

from app.simulator.context.simulation_context import SimulationContext
from app.simulator.core.base_engine import BaseEngine
from app.simulator.economy.engine import EconomyConfig, EconomyEngine
from app.simulator.events.base import ResourceEvent


class EconomyEngineAdapter(BaseEngine):
    """Wraps EconomyEngine (pure-functional) to satisfy BaseEngine interface.

    Reads active player count from ctx, calls EconomyEngine.step(),
    mutates ctx.economy_state, and publishes a ResourceEvent per tick.
    The inner EconomyEngine is untouched and its unit tests stay green.
    """

    def __init__(self, config: EconomyConfig, rng_from_ctx: bool = True) -> None:
        self._config = config
        self._rng_from_ctx = rng_from_ctx
        self._inner: EconomyEngine | None = None

    def initialize(self, ctx: SimulationContext) -> None:
        self._inner = EconomyEngine(self._config, ctx.rng)

    def update(self, ctx: SimulationContext) -> None:
        assert self._inner is not None, "initialize() must be called before update()"
        active_count = len(ctx.active_players)
        result = self._inner.step(ctx.current_day, max(active_count, 1))

        ctx.economy_state.apply_economy_result(
            gold_income=result.gold_income,
            gold_cost=result.gold_cost,
            inflation_rate=result.inflation_rate,
            net_output=result.net_output,
        )

        # Distribute gold to each active player
        per_player_income = result.gold_income / max(active_count, 1)
        per_player_cost = result.gold_cost / max(active_count, 1)
        for player in ctx.active_players:
            player.gold += per_player_income - per_player_cost

        ctx.event_bus.publish(
            ResourceEvent(
                timestamp=ctx.current_day,
                resource="gold",
                delta=result.net_output,
            )
        )

    def shutdown(self, ctx: SimulationContext) -> None:
        pass
