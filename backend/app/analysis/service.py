from __future__ import annotations

from pydantic import BaseModel

from app.simulator.results.result_store import ResultStore
from .economy import EconomyAnalyzer, EconomyReport
from .growth_curve import GrowthCurveAnalyzer, GrowthCurveReport
from .lifecycle import LifecycleAnalyzer, LifecycleReport
from .resource_gap import ResourceGapAnalyzer, ResourceGapReport


class CombinedReport(BaseModel):
    run_id: str
    economy: EconomyReport
    growth_curve: GrowthCurveReport
    lifecycle: LifecycleReport
    resource_gap: ResourceGapReport


class AnalysisService:
    """Fan-out orchestrator: loads snapshots from disk and runs all 4 analyzers."""

    def __init__(self, inflation_threshold: float = 0.2) -> None:
        self._economy = EconomyAnalyzer(inflation_threshold)
        self._growth = GrowthCurveAnalyzer()
        self._lifecycle = LifecycleAnalyzer()
        self._gap = ResourceGapAnalyzer()

    def run(self, run_id: str, result_path: str) -> CombinedReport:
        """Load snapshot file and run all 4 analyzers.

        Args:
            run_id: Identifier for the simulation run.
            result_path: Path to .parquet or .jsonl snapshot file.

        Returns:
            CombinedReport with all 4 dimension reports.
        """
        records = ResultStore.load(result_path)
        return CombinedReport(
            run_id=run_id,
            economy=self._economy.analyze(records, run_id),
            growth_curve=self._growth.analyze(records, run_id),
            lifecycle=self._lifecycle.analyze(records, run_id),
            resource_gap=self._gap.analyze(records, run_id),
        )
