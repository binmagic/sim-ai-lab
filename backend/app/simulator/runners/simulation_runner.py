from __future__ import annotations

import uuid
from pathlib import Path
from typing import Any

import numpy as np
import yaml

from app.simulator.collectors.result_collector import ResultCollector
from app.simulator.context.simulation_context import SimulationContext
from app.simulator.context.state import Population
from app.simulator.core.base_engine import BaseEngine
from app.simulator.economy.engine import EconomyConfig
from app.simulator.engines.economy import EconomyEngineAdapter
from app.simulator.engines.growth import GrowthEngineAdapter
from app.simulator.engines.lifecycle import LifecycleEngineAdapter
from app.simulator.growth.engine import GrowthConfig
from app.simulator.lifecycle.engine import LifecycleConfig
from app.simulator.results.result_store import ResultStore
from app.simulator.results.simulation_result import SimulationResult
from app.simulator.scheduler.scheduler import Scheduler
from app.simulator.timeline.timeline_engine import TimelineEngine


class SimulationRunner:
    """Main entry point for running a simulation experiment.

    Usage:
        runner = SimulationRunner()
        result = runner.run("configs/simulation/baseline_v1.yaml", days=90, seed=42)
    """

    def run(
        self,
        scenario_path: str | Path,
        days: int | None = None,
        seed: int | None = None,
    ) -> SimulationResult:
        """Load YAML scenario, run simulation, persist snapshots.

        Args:
            scenario_path: Path to scenario YAML (relative to cwd or absolute).
            days: Override duration from YAML if provided.
            seed: Override seed from YAML if provided.

        Returns:
            SimulationResult with metadata and path to snapshot file.
        """
        scenario_path = Path(scenario_path)
        cfg = self._load_yaml(scenario_path)

        run_id = str(uuid.uuid4())[:8]
        actual_days = days if days is not None else cfg.get("duration_days", 90)
        actual_seed = seed if seed is not None else cfg.get("seed", 42)

        rng = np.random.default_rng(actual_seed)
        population = Population(**cfg.get("population", {}))

        ctx = SimulationContext(population=population, rng=rng)

        economy_cfg = EconomyConfig(**cfg.get("economy", {}))
        growth_cfg = GrowthConfig(**cfg.get("growth", {}))
        lifecycle_cfg = LifecycleConfig(**cfg.get("lifecycle", {}))

        engines: list[BaseEngine] = [
            EconomyEngineAdapter(economy_cfg),
            GrowthEngineAdapter(growth_cfg),
            LifecycleEngineAdapter(lifecycle_cfg),
        ]

        scheduler = Scheduler()
        timeline = TimelineEngine(scheduler)
        collector = ResultCollector()
        store = ResultStore()

        for engine in engines:
            engine.initialize(ctx)

        for _ in range(actual_days):
            timeline.tick(ctx)
            for engine in engines:
                engine.update(ctx)
            collector.collect(ctx)

        for engine in engines:
            engine.shutdown(ctx)

        snapshots = collector.flush()
        result_path, meta_path = store.save(snapshots, run_id)

        return SimulationResult(
            run_id=run_id,
            scenario=str(scenario_path),
            seed=actual_seed,
            days=actual_days,
            population_size=population.size,
            snapshot_count=len(snapshots),
            result_path=str(result_path),
            meta_path=str(meta_path),
        )

    @staticmethod
    def _load_yaml(path: Path) -> dict[str, Any]:
        with path.open(encoding="utf-8") as f:
            return yaml.safe_load(f) or {}
