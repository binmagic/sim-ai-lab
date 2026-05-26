from __future__ import annotations

import numpy as np
import pytest

from app.simulator.gacha.simulator import GachaConfig, GachaSimulator


def test_gacha_pity_triggers_at_90() -> None:
    # Arrange
    config = GachaConfig(pity_count=90, base_rate=0.006)
    rng = np.random.default_rng(42)
    sim = GachaSimulator(config, rng)

    # Act
    results = sim.pull_n(90)

    # Assert — 90th pull must be guaranteed
    assert results[89] is True


def test_gacha_batch_stats_returns_distribution() -> None:
    config = GachaConfig(pity_count=90, base_rate=0.006)
    rng = np.random.default_rng(0)
    sim = GachaSimulator(config, rng)

    stats = sim.batch_stats(trials=1000)

    assert stats.avg_cost > 0
    assert stats.p95_cost >= stats.median_cost >= stats.avg_cost * 0.5
    assert len(stats.pity_distribution) > 0


def test_gacha_deterministic_with_same_seed() -> None:
    config = GachaConfig(pity_count=90, base_rate=0.006)

    results_a = GachaSimulator(config, np.random.default_rng(7)).pull_n(100)
    results_b = GachaSimulator(config, np.random.default_rng(7)).pull_n(100)

    assert results_a == results_b
