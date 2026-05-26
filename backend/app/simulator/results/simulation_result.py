from __future__ import annotations

from pydantic import BaseModel


class SimulationResult(BaseModel):
    run_id: str
    scenario: str
    seed: int
    days: int
    population_size: int
    snapshot_count: int
    result_path: str
    meta_path: str
