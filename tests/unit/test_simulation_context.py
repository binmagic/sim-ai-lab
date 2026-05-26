from __future__ import annotations

import numpy as np
import pytest

from app.simulator.context.simulation_context import SimulationContext
from app.simulator.context.state import Population


def test_player_count():
    ctx = SimulationContext(Population(size=50), rng=np.random.default_rng(0))
    assert len(ctx.players) == 50


def test_unique_player_ids():
    ctx = SimulationContext(Population(size=20), rng=np.random.default_rng(0))
    ids = {p.player_id for p in ctx.players}
    assert len(ids) == 20


def test_active_players_initially_all():
    ctx = SimulationContext(Population(size=10), rng=np.random.default_rng(0))
    assert len(ctx.active_players) == 10


def test_rng_determinism():
    r1 = np.random.default_rng(42).normal()
    r2 = np.random.default_rng(42).normal()
    assert r1 == r2


def test_economy_state_starts_zero():
    ctx = SimulationContext(Population(size=5), rng=np.random.default_rng(0))
    assert ctx.economy_state.total_gold_income == 0.0
