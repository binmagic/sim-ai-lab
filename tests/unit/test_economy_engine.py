from __future__ import annotations

import numpy as np

from app.simulator.economy.engine import EconomyConfig, EconomyEngine


def test_economy_step_returns_positive_income() -> None:
    config = EconomyConfig(daily_gold_source=1000, sink_ratio=0.75)
    rng = np.random.default_rng(42)
    engine = EconomyEngine(config, rng)

    result = engine.step(day=1, agent_count=100)

    assert result.gold_income > 0
    assert result.gold_cost > 0
    assert result.day == 1


def test_economy_inflation_rate_within_bounds() -> None:
    config = EconomyConfig(daily_gold_source=1000, sink_ratio=0.75)
    rng = np.random.default_rng(0)
    engine = EconomyEngine(config, rng)

    result = engine.step(day=1, agent_count=1000)

    assert 0.0 <= result.inflation_rate <= 1.0


def test_economy_deterministic_with_same_seed() -> None:
    config = EconomyConfig(daily_gold_source=1000, sink_ratio=0.75)

    r1 = EconomyEngine(config, np.random.default_rng(99)).step(1, 500)
    r2 = EconomyEngine(config, np.random.default_rng(99)).step(1, 500)

    assert r1.gold_income == r2.gold_income
    assert r1.inflation_rate == r2.inflation_rate
