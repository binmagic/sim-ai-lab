from __future__ import annotations

import numpy as np
import pytest

from app.simulator.context.simulation_context import SimulationContext
from app.simulator.context.state import Population
from app.simulator.scheduler.scheduler import Scheduler
from app.simulator.timeline.timeline_engine import TimelineEngine
from app.simulator.events.base import ResourceEvent


def _make_ctx() -> SimulationContext:
    return SimulationContext(Population(size=5), rng=np.random.default_rng(0))


def test_tick_advances_day():
    ctx = _make_ctx()
    tl = TimelineEngine(Scheduler())
    assert ctx.current_day == 0
    tl.tick(ctx)
    assert ctx.current_day == 1
    tl.tick(ctx)
    assert ctx.current_day == 2


def test_tick_drains_scheduled_event():
    ctx = _make_ctx()
    s = Scheduler()
    tl = TimelineEngine(s)
    received: list = []
    ctx.event_bus.subscribe(ResourceEvent, received.append)

    e = ResourceEvent(timestamp=0, delta=50.0)
    s.schedule(e, delay_days=2)

    tl.tick(ctx)  # day 1 — not yet due
    assert received == []
    tl.tick(ctx)  # day 2 — due
    assert received == [e]


def test_world_state_synced():
    ctx = _make_ctx()
    tl = TimelineEngine(Scheduler())
    tl.tick(ctx)
    assert ctx.world_state.server_day == 1
