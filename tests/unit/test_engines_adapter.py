from __future__ import annotations

import numpy as np

from app.simulator.context.simulation_context import SimulationContext
from app.simulator.context.state import Population
from app.simulator.economy.engine import EconomyConfig
from app.simulator.engines.economy import EconomyEngineAdapter
from app.simulator.engines.growth import GrowthEngineAdapter
from app.simulator.engines.lifecycle import LifecycleEngineAdapter
from app.simulator.growth.engine import GrowthConfig
from app.simulator.lifecycle.engine import LifecycleConfig
from app.simulator.events.base import ResourceEvent
from app.simulator.scheduler.scheduler import Scheduler
from app.simulator.timeline.timeline_engine import TimelineEngine


def _ctx(n: int = 5) -> SimulationContext:
    return SimulationContext(Population(size=n), rng=np.random.default_rng(99))


def test_economy_adapter_mutates_ctx():
    ctx = _ctx()
    cfg = EconomyConfig(daily_gold_source=1000, sink_ratio=0.75)
    a = EconomyEngineAdapter(cfg)
    a.initialize(ctx)
    TimelineEngine(Scheduler()).tick(ctx)
    a.update(ctx)
    assert ctx.economy_state.total_gold_income > 0


def test_economy_adapter_publishes_event():
    ctx = _ctx()
    received: list = []
    ctx.event_bus.subscribe(ResourceEvent, received.append)
    cfg = EconomyConfig(daily_gold_source=500, sink_ratio=0.5)
    a = EconomyEngineAdapter(cfg)
    a.initialize(ctx)
    TimelineEngine(Scheduler()).tick(ctx)
    a.update(ctx)
    assert len(received) == 1
    assert received[0].resource == "gold"


def test_growth_adapter_levels_up():
    ctx = _ctx(3)
    cfg = GrowthConfig(max_level=100, exp_per_level=100.0, exp_scale=1.0, power_per_level=50.0)
    a = GrowthEngineAdapter(cfg)
    a.initialize(ctx)
    for _ in range(5):
        TimelineEngine(Scheduler()).tick(ctx)
        a.update(ctx)
    # After 5 days with 150 exp/day > 100 exp for level 2
    assert any(p.level >= 2 for p in ctx.players)


def test_lifecycle_adapter_tracks_stage():
    ctx = _ctx(5)
    cfg = LifecycleConfig()
    a = LifecycleEngineAdapter(cfg)
    a.initialize(ctx)
    TimelineEngine(Scheduler()).tick(ctx)
    a.update(ctx)
    for p in ctx.players:
        assert p.stage in {"newcomer", "growth", "stable", "burnout", "churned"}


def test_lifecycle_churn_is_sticky():
    ctx = _ctx(2)
    # Force immediate churn by setting very low retention_intent
    for p in ctx.players:
        p.retention_intent = 0.001
    cfg = LifecycleConfig(churn_threshold=0.5)
    a = LifecycleEngineAdapter(cfg)
    a.initialize(ctx)
    tl = TimelineEngine(Scheduler())
    tl.tick(ctx)
    a.update(ctx)
    churned = [p for p in ctx.players if p.stage == "churned"]
    # All should churn with retention_intent way below threshold
    assert len(churned) == 2
    tl.tick(ctx)
    a.update(ctx)
    # Still churned (sticky)
    assert all(not p.active for p in ctx.players)
