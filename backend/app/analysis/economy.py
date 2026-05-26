from __future__ import annotations

from pydantic import BaseModel
import pandas as pd


class ResourceCurveDay(BaseModel):
    day: int
    avg_gold_income: float
    avg_gold_cost: float
    avg_net_output: float
    avg_inflation_rate: float


class EconomyReport(BaseModel):
    """资源曲线分析报告 (设计文档 §23 — 资源曲线维度)."""

    experiment_id: str
    avg_inflation_rate: float
    max_inflation_rate: float
    sink_deficit_days: int
    is_healthy: bool
    daily_curve: list[ResourceCurveDay]


class EconomyAnalyzer:
    """Analyze resource curve: income/cost/inflation per day, aggregated across agents.

    Args:
        inflation_threshold: Days above this rate count as unhealthy.
    """

    def __init__(self, inflation_threshold: float = 0.2) -> None:
        self._threshold = inflation_threshold

    def analyze(self, results: list[dict], experiment_id: str) -> EconomyReport:
        """Run economy analysis on DailySnapshot records.

        Args:
            results: List of DailySnapshot dicts (from ResultStore.load).
            experiment_id: Identifier for this analysis run.

        Returns:
            EconomyReport with time-series curve and aggregate health metrics.
        """
        df = pd.DataFrame(results)

        # Population-level daily aggregates (only active players have non-zero income)
        active = df[df["active"].astype(bool)] if "active" in df.columns else df
        daily = (
            active.groupby("day")[["gold_income", "gold_cost", "net_output", "inflation_rate"]]
            .mean()
            .reset_index()
        )

        avg_inflation = float(daily["inflation_rate"].mean())
        max_inflation = float(daily["inflation_rate"].max())
        sink_deficit_days = int((daily["net_output"] < 0).sum())

        curve = [
            ResourceCurveDay(
                day=int(row["day"]),
                avg_gold_income=round(float(row["gold_income"]), 2),
                avg_gold_cost=round(float(row["gold_cost"]), 2),
                avg_net_output=round(float(row["net_output"]), 2),
                avg_inflation_rate=round(float(row["inflation_rate"]), 4),
            )
            for _, row in daily.iterrows()
        ]

        return EconomyReport(
            experiment_id=experiment_id,
            avg_inflation_rate=round(avg_inflation, 4),
            max_inflation_rate=round(max_inflation, 4),
            sink_deficit_days=sink_deficit_days,
            is_healthy=avg_inflation < self._threshold and sink_deficit_days < 30,
            daily_curve=curve,
        )
