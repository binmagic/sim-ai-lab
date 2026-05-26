from __future__ import annotations

from pydantic import BaseModel
import numpy as np
import pandas as pd


class LevelPercentiles(BaseModel):
    p25: int
    p50: int
    p75: int
    p95: int


class GrowthCurveReport(BaseModel):
    """成长曲线分析报告 (设计文档 §23 — 成长曲线维度)."""

    experiment_id: str
    avg_final_level: float
    avg_final_power: float
    avg_days_to_max: float
    level_percentiles_final_day: LevelPercentiles
    # Daily average level progression
    daily_avg_level: list[dict]  # [{day, avg_level, avg_power}]


class GrowthCurveAnalyzer:
    """Analyze player growth trajectory: level/power progression and time-to-max."""

    def analyze(self, results: list[dict], experiment_id: str) -> GrowthCurveReport:
        """Compute growth curve metrics from DailySnapshot records.

        Args:
            results: List of DailySnapshot dicts.
            experiment_id: Identifier for this analysis run.

        Returns:
            GrowthCurveReport with progression metrics and daily curve.
        """
        df = pd.DataFrame(results)
        active = df[df["active"].astype(bool)] if "active" in df.columns else df

        last_day = int(df["day"].max())
        final = active[active["day"] == last_day]

        avg_final_level = round(float(final["level"].mean()), 2) if not final.empty else 0.0
        avg_final_power = round(float(final["combat_power"].mean()), 2) if not final.empty else 0.0

        # Days-to-max: estimate from final total_exp growth rate
        avg_daily_exp = 0.0
        if "total_exp" in active.columns and last_day > 0:
            avg_daily_exp = float(active.groupby("agent_id")["total_exp"].max().mean()) / last_day
        # Use a rough max-exp estimate (sum of geometric series for 100 levels)
        max_exp_approx = sum(1000.0 * (1.1 ** i) for i in range(99))
        avg_days_to_max = round(max_exp_approx / max(avg_daily_exp, 1.0), 1)

        # Level percentiles on final day
        if not final.empty and "level" in final.columns:
            levels = final["level"].values
            pct = LevelPercentiles(
                p25=int(np.percentile(levels, 25)),
                p50=int(np.percentile(levels, 50)),
                p75=int(np.percentile(levels, 75)),
                p95=int(np.percentile(levels, 95)),
            )
        else:
            pct = LevelPercentiles(p25=0, p50=0, p75=0, p95=0)

        daily_groups = (
            active.groupby("day")[["level", "combat_power"]]
            .mean()
            .reset_index()
        )
        daily_avg_level = [
            {
                "day": int(row["day"]),
                "avg_level": round(float(row["level"]), 2),
                "avg_power": round(float(row["combat_power"]), 2),
            }
            for _, row in daily_groups.iterrows()
        ]

        return GrowthCurveReport(
            experiment_id=experiment_id,
            avg_final_level=avg_final_level,
            avg_final_power=avg_final_power,
            avg_days_to_max=avg_days_to_max,
            level_percentiles_final_day=pct,
            daily_avg_level=daily_avg_level,
        )
