from __future__ import annotations

from pydantic import BaseModel


class SimulationRunRequest(BaseModel):
    scenario: str = "configs/simulation/baseline_v1.yaml"
    seed: int = 42
    days: int | None = None


class SimulationRunResponse(BaseModel):
    run_id: str
    scenario: str
    seed: int
    days: int
    population_size: int
    snapshot_count: int
    result_path: str
    meta_path: str


class SnapshotPage(BaseModel):
    run_id: str
    day: int | None
    snapshots: list[dict]
    total: int
