from __future__ import annotations

from app.simulator.context.simulation_context import SimulationContext
from app.simulator.scheduler.scheduler import Scheduler


class TimelineEngine:
    """Advances the simulation by one day per tick.

    Drains the scheduler for the current day and re-publishes due events
    onto the EventBus. SimPy is the P1 swap point: replace tick() internals.
    """

    def __init__(self, scheduler: Scheduler) -> None:
        self._scheduler = scheduler

    def tick(self, ctx: SimulationContext) -> None:
        """Advance ctx.current_day by 1 and drain any scheduled events."""
        ctx.current_day += 1
        ctx.world_state.server_day = ctx.current_day
        for event in self._scheduler.pop_due(ctx.current_day):
            ctx.event_bus.publish(event)
