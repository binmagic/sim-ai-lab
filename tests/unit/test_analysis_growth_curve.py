from __future__ import annotations

from app.analysis.growth_curve import GrowthCurveAnalyzer


def _snapshots(n_days: int = 30, n_agents: int = 10) -> list[dict]:
    records = []
    for day in range(1, n_days + 1):
        for i in range(n_agents):
            records.append(
                {
                    "day": day,
                    "agent_id": f"p{i:05d}",
                    "active": True,
                    "gold": 0.0,
                    "diamond": 0.0,
                    "gold_income": 50.0,
                    "gold_cost": 37.5,
                    "net_output": 12.5,
                    "inflation_rate": 0.25,
                    "level": min(day, 30),
                    "combat_power": float(min(day, 30) * 50),
                    "total_exp": float(day * 150),
                    "stage": "growth",
                    "content_completion_rate": day / 120.0,
                    "graduation_days": max(0.0, 120.0 - day),
                }
            )
    return records


def test_avg_final_level_positive():
    report = GrowthCurveAnalyzer().analyze(_snapshots(30, 10), "r1")
    assert report.avg_final_level > 0


def test_daily_avg_level_length():
    report = GrowthCurveAnalyzer().analyze(_snapshots(20, 5), "r1")
    assert len(report.daily_avg_level) == 20


def test_percentiles_ordered():
    report = GrowthCurveAnalyzer().analyze(_snapshots(30, 20), "r1")
    pct = report.level_percentiles_final_day
    assert pct.p25 <= pct.p50 <= pct.p75 <= pct.p95


def test_days_to_max_positive():
    report = GrowthCurveAnalyzer().analyze(_snapshots(30, 5), "r1")
    assert report.avg_days_to_max > 0
