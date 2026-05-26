from __future__ import annotations

from app.analysis.lifecycle import LifecycleAnalyzer


def _snapshots(n_days: int = 30, n_agents: int = 10) -> list[dict]:
    records = []
    for day in range(1, n_days + 1):
        for i in range(n_agents):
            # Last 5 agents churn on day 20+
            churned = i >= 8 and day >= 20
            records.append(
                {
                    "day": day,
                    "agent_id": f"p{i:05d}",
                    "active": not churned,
                    "gold": 0.0,
                    "diamond": 0.0,
                    "gold_income": 0.0,
                    "gold_cost": 0.0,
                    "net_output": 0.0,
                    "inflation_rate": 0.0,
                    "level": 5,
                    "combat_power": 250.0,
                    "total_exp": 5000.0,
                    "stage": "churned" if churned else "growth",
                    "content_completion_rate": 0.3,
                    "graduation_days": 90.0,
                }
            )
    return records


def test_churn_rate_on_last_day():
    report = LifecycleAnalyzer().analyze(_snapshots(30, 10), "r1")
    # 2 out of 10 are churned on last day
    assert report.churn_rate == 0.2


def test_d1_near_one():
    report = LifecycleAnalyzer().analyze(_snapshots(30, 10), "r1")
    # All active on day 1
    assert report.d1 == 1.0


def test_d30_below_d1():
    report = LifecycleAnalyzer().analyze(_snapshots(30, 10), "r1")
    assert report.d30 <= report.d1


def test_avg_graduation_days_positive():
    report = LifecycleAnalyzer().analyze(_snapshots(30, 5), "r1")
    assert report.avg_graduation_days > 0
