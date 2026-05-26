from __future__ import annotations

from app.simulator.collectors.daily_snapshot import DailySnapshot
from app.simulator.context.simulation_context import SimulationContext


class ResultCollector:
    """Collects one DailySnapshot per active/churned player per tick."""

    def __init__(self) -> None:
        self._rows: list[DailySnapshot] = []

    def collect(self, ctx: SimulationContext) -> None:
        """Snapshot every player (active or newly churned) for today."""
        eco = ctx.economy_state
        active_count = max(len(ctx.active_players), 1)
        per_player_income = eco.last_gold_income / active_count
        per_player_cost = eco.last_gold_cost / active_count

        for player in ctx.players:
            self._rows.append(
                DailySnapshot(
                    day=ctx.current_day,
                    agent_id=player.player_id,
                    active=player.active,
                    gold=round(player.gold, 2),
                    diamond=round(player.diamond, 2),
                    gold_income=round(per_player_income, 2) if player.active else 0.0,
                    gold_cost=round(per_player_cost, 2) if player.active else 0.0,
                    net_output=round(per_player_income - per_player_cost, 2) if player.active else 0.0,
                    inflation_rate=eco.last_inflation_rate,
                    level=player.level,
                    combat_power=round(player.power, 2),
                    total_exp=round(player.total_exp, 2),
                    stage=player.stage,
                    content_completion_rate=player.content_completion_rate,
                    graduation_days=player.graduation_days,
                )
            )

    def flush(self) -> list[DailySnapshot]:
        rows, self._rows = self._rows, []
        return rows
