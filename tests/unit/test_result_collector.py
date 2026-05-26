from __future__ import annotations

import numpy as np

from app.simulator.collectors.daily_snapshot import DailySnapshot
from app.simulator.collectors.result_collector import ResultCollector
from app.simulator.context.simulation_context import SimulationContext
from app.simulator.context.state import Population
from app.simulator.engines.economy import EconomyEngineAdapter
from app.simulator.economy.engine import EconomyConfig
from app.simulator.scheduler.scheduler import Scheduler
from app.simulator.timeline.timeline_engine import TimelineEngine


def _run_one_tick(n: int = 10) -> tuple[SimulationContext, list[DailySnapshot]]:
    ctx = SimulationContext(Population(size=n), rng=np.random.default_rng(7))
    cfg = EconomyConfig(daily_gold_source=1000, sink_ratio=0.75)
    adapter = EconomyEngineAdapter(cfg)
    adapter.initialize(ctx)
    tl = TimelineEngine(Scheduler())
    tl.tick(ctx)
    adapter.update(ctx)
    collector = ResultCollector()
    collector.collect(ctx)
    return ctx, collector.flush()


def test_snapshot_count():
    _, snaps = _run_one_tick(10)
    assert len(snaps) == 10


def test_snapshot_fields_present():
    _, snaps = _run_one_tick(5)
    snap = snaps[0]
    assert snap.day == 1
    assert snap.agent_id.startswith("p")
    assert isinstance(snap.gold, float)
    assert isinstance(snap.level, int)
    assert isinstance(snap.stage, str)


def test_flush_clears_collector():
    ctx = SimulationContext(Population(size=5), rng=np.random.default_rng(1))
    collector = ResultCollector()
    collector.collect(ctx)
    collector.flush()
    assert collector.flush() == []
