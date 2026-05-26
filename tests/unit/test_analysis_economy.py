from __future__ import annotations

from app.analysis.economy import EconomyAnalyzer


def _snapshots(n_days: int = 30, surplus: bool = True) -> list[dict]:
    records = []
    for day in range(1, n_days + 1):
        for i in range(10):
            records.append(
                {
                    "day": day,
                    "agent_id": f"p{i:05d}",
                    "active": True,
                    "gold": 100.0,
                    "diamond": 0.0,
                    "gold_income": 100.0,
                    "gold_cost": 75.0 if surplus else 110.0,
                    "net_output": 25.0 if surplus else -10.0,
                    "inflation_rate": 0.25 if surplus else -0.1,
                    "level": 5,
                    "combat_power": 250.0,
                    "total_exp": 5000.0,
                    "stage": "growth",
                    "content_completion_rate": 0.2,
                    "graduation_days": 90.0,
                }
            )
    return records


def test_healthy_economy():
    report = EconomyAnalyzer(inflation_threshold=0.3).analyze(_snapshots(surplus=True), "r1")
    assert report.is_healthy
    assert report.sink_deficit_days == 0
    assert report.avg_inflation_rate > 0


def test_unhealthy_economy():
    report = EconomyAnalyzer(inflation_threshold=0.1).analyze(_snapshots(surplus=False), "r2")
    assert not report.is_healthy
    assert report.sink_deficit_days == 30


def test_daily_curve_length():
    report = EconomyAnalyzer().analyze(_snapshots(n_days=15), "r3")
    assert len(report.daily_curve) == 15
