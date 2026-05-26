from __future__ import annotations

from pydantic import BaseModel
import pandas as pd


class LifecycleReport(BaseModel):
    """生命周期分析报告 (设计文档 §23 — 生命周期维度), D-retention 折叠为子字段."""

    experiment_id: str
    avg_graduation_days: float
    avg_content_completion: float
    burnout_rate: float
    churn_rate: float
    # Retention sub-fields (folded from retention.py)
    d1: float
    d7: float
    d14: float
    d30: float


class LifecycleAnalyzer:
    """Analyze player lifecycle stages, content graduation speed, and D-retention.

    Retention D1/D7/D14/D30 is computed from per-agent `active` flags — requires
    snapshots to have both `agent_id` and `day` columns.
    """

    def analyze(self, results: list[dict], experiment_id: str) -> LifecycleReport:
        """Compute lifecycle + retention metrics from DailySnapshot records.

        Args:
            results: List of DailySnapshot dicts.
            experiment_id: Identifier for this analysis run.

        Returns:
            LifecycleReport with stage rates and D1/D7/D14/D30.
        """
        df = pd.DataFrame(results)
        total_agents = len(df["agent_id"].unique()) if "agent_id" in df.columns else 1

        stage_col = "stage" in df.columns
        burnout_rate = 0.0
        churn_rate = 0.0
        if stage_col:
            last_day = df["day"].max()
            last = df[df["day"] == last_day]
            total_last = max(len(last), 1)
            burnout_rate = round(len(last[last["stage"] == "burnout"]) / total_last, 4)
            churn_rate = round(len(last[last["stage"] == "churned"]) / total_last, 4)

        avg_graduation = (
            round(float(df["graduation_days"].mean()), 1)
            if "graduation_days" in df.columns
            else 0.0
        )
        avg_completion = (
            round(float(df["content_completion_rate"].mean()), 3)
            if "content_completion_rate" in df.columns
            else 0.0
        )

        def retention_at(day: int) -> float:
            if "day" not in df.columns or "active" not in df.columns:
                return 0.0
            snapshot = df[df["day"] == day]
            if snapshot.empty:
                return 0.0
            active_count = int(snapshot["active"].astype(bool).sum())
            return round(active_count / total_agents, 4)

        return LifecycleReport(
            experiment_id=experiment_id,
            avg_graduation_days=avg_graduation,
            avg_content_completion=avg_completion,
            burnout_rate=burnout_rate,
            churn_rate=churn_rate,
            d1=retention_at(1),
            d7=retention_at(7),
            d14=retention_at(14),
            d30=retention_at(30),
        )
