from __future__ import annotations

from pydantic import BaseModel
import pandas as pd


class GapWindow(BaseModel):
    start_day: int
    end_day: int
    length: int
    avg_deficit: float


class ResourceGapReport(BaseModel):
    """资源断层分析报告 (设计文档 §23 — 资源断层维度).

    A deficit day is any day where population-average gold_cost > gold_income.
    """

    experiment_id: str
    deficit_days: int
    deficit_rate: float
    max_consecutive_deficit: int
    avg_deficit_amount: float
    gap_windows: list[GapWindow]


class ResourceGapAnalyzer:
    """Detect days where resource cost exceeds income and identify gap windows."""

    def analyze(self, results: list[dict], experiment_id: str) -> ResourceGapReport:
        """Compute resource gap metrics from DailySnapshot records.

        Args:
            results: List of DailySnapshot dicts.
            experiment_id: Identifier for this analysis run.

        Returns:
            ResourceGapReport with deficit day count, rate, and gap windows.
        """
        df = pd.DataFrame(results)
        active = df[df["active"].astype(bool)] if "active" in df.columns else df

        daily = (
            active.groupby("day")[["gold_income", "gold_cost", "net_output"]]
            .mean()
            .reset_index()
            .sort_values("day")
        )

        daily["is_deficit"] = daily["gold_cost"] > daily["gold_income"]
        deficit_days = int(daily["is_deficit"].sum())
        total_days = max(len(daily), 1)
        deficit_rate = round(deficit_days / total_days, 4)

        deficit_amounts = daily[daily["is_deficit"]]["net_output"]
        avg_deficit = round(float(deficit_amounts.mean()), 2) if deficit_days > 0 else 0.0

        # Find consecutive gap windows
        gap_windows: list[GapWindow] = []
        in_gap = False
        gap_start = 0
        max_consec = 0
        current_consec = 0

        for _, row in daily.iterrows():
            if row["is_deficit"]:
                if not in_gap:
                    gap_start = int(row["day"])
                    in_gap = True
                current_consec += 1
                max_consec = max(max_consec, current_consec)
            else:
                if in_gap:
                    end_day = int(row["day"]) - 1
                    window_df = daily[
                        (daily["day"] >= gap_start) & (daily["day"] <= end_day)
                    ]
                    gap_windows.append(
                        GapWindow(
                            start_day=gap_start,
                            end_day=end_day,
                            length=current_consec,
                            avg_deficit=round(float(window_df["net_output"].mean()), 2),
                        )
                    )
                    in_gap = False
                    current_consec = 0

        # Close open window at end of series
        if in_gap and not daily.empty:
            end_day = int(daily["day"].max())
            window_df = daily[daily["day"] >= gap_start]
            gap_windows.append(
                GapWindow(
                    start_day=gap_start,
                    end_day=end_day,
                    length=current_consec,
                    avg_deficit=round(float(window_df["net_output"].mean()), 2),
                )
            )

        return ResourceGapReport(
            experiment_id=experiment_id,
            deficit_days=deficit_days,
            deficit_rate=deficit_rate,
            max_consecutive_deficit=max_consec,
            avg_deficit_amount=avg_deficit,
            gap_windows=gap_windows,
        )
