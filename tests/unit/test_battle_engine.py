from __future__ import annotations

import numpy as np

from app.simulator.battle.engine import BattleConfig, BattleEngine


def test_battle_win_rate_higher_power_wins_more() -> None:
    config = BattleConfig(base_win_rate=0.5, power_scale=1.0)
    rng = np.random.default_rng(42)
    engine = BattleEngine(config, rng)

    strong = engine.simulate(player_power=10000, enemy_power=1000)
    weak = engine.simulate(player_power=1000, enemy_power=10000)

    assert strong.win_rate > weak.win_rate


def test_battle_win_rate_clamped_to_unit_interval() -> None:
    config = BattleConfig(base_win_rate=0.5, power_scale=10.0)
    rng = np.random.default_rng(0)
    engine = BattleEngine(config, rng)

    result = engine.simulate(player_power=99999, enemy_power=1)

    assert 0.0 <= result.win_rate <= 1.0
