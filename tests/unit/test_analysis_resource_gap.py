from __future__ import annotations

from app.analysis.resource_gap import ResourceGapAnalyzer


def _surplus_snapshots(n_days: int = 30, n_agents: int = 5) -> list[dict]:
    return [
        {
            "day": day,
            "agent_id": f"p{i:05d}",
            "active": True,
            "gold": 0.0, "diamond": 0.0,
            "gold_income": 100.0, "gold_cost": 75.0, "net_output": 25.0,
            "inflation_rate": 0.25,
            "level": 5, "combat_power": 250.0, "total_exp": 5000.0,
            "stage": "growth", "content_completion_rate": 0.2, "graduation_days": 90.0,
        }
        for day in range(1, n_days + 1)
        for i in range(n_agents)
    ]


def _deficit_snapshots(deficit_days: list[int], n_agents: int = 5) -> list[dict]:
    all_days = range(1, max(deficit_days) + 1)
    records = []
    for day in all_days:
        for i in range(n_agents):
            is_def = day in deficit_days
            records.append(
                {
                    "day": day,
                    "agent_id": f"p{i:05d}",
                    "active": True,
                    "gold": 0.0, "diamond": 0.0,
                    "gold_income": 100.0,
                    "gold_cost": 120.0 if is_def else 75.0,
                    "net_output": -20.0 if is_def else 25.0,
                    "inflation_rate": -0.2 if is_def else 0.25,
                    "level": 5, "combat_power": 250.0, "total_exp": 5000.0,
                    "stage": "growth", "content_completion_rate": 0.2, "graduation_days": 90.0,
                }
            )
    return records


def test_no_deficit():
    report = ResourceGapAnalyzer().analyze(_surplus_snapshots(), "r1")
    assert report.deficit_days == 0
    assert report.deficit_rate == 0.0
    assert report.gap_windows == []


def test_deficit_days_counted():
    report = ResourceGapAnalyzer().analyze(_deficit_snapshots([5, 6, 7]), "r2")
    assert report.deficit_days == 3


def test_consecutive_window_detected():
    report = ResourceGapAnalyzer().analyze(_deficit_snapshots([3, 4, 5]), "r3")
    assert report.max_consecutive_deficit == 3
    assert len(report.gap_windows) == 1
    assert report.gap_windows[0].length == 3


def test_two_separate_windows():
    report = ResourceGapAnalyzer().analyze(_deficit_snapshots([2, 5]), "r4")
    assert len(report.gap_windows) == 2
