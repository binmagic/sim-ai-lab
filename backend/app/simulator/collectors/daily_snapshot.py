from __future__ import annotations

from pydantic import BaseModel


class DailySnapshot(BaseModel):
    """One row per (day, agent_id) — flat schema satisfying all 4 analyzers."""

    # identity
    day: int
    agent_id: str
    active: bool
    # economy — resource curve + resource gap
    gold: float
    diamond: float
    gold_income: float
    gold_cost: float
    net_output: float
    inflation_rate: float
    # growth — growth curve
    level: int
    combat_power: float
    total_exp: float
    # lifecycle — lifecycle + retention sub-fields
    stage: str
    content_completion_rate: float
    graduation_days: float
