from __future__ import annotations

from fastapi import APIRouter, HTTPException
from pathlib import Path

from app.schemas.simulation import SimulationRunRequest, SimulationRunResponse, SnapshotPage
from app.simulator.results.result_store import ResultStore
from app.simulator.runners.simulation_runner import SimulationRunner

router = APIRouter()

_runner = SimulationRunner()


@router.post("/run", response_model=SimulationRunResponse)
def run_simulation(body: SimulationRunRequest) -> SimulationRunResponse:
    try:
        result = _runner.run(body.scenario, days=body.days, seed=body.seed)
        return SimulationRunResponse(**result.model_dump())
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=f"Scenario not found: {exc}") from exc


@router.get("/{run_id}/snapshots", response_model=SnapshotPage)
def get_snapshots(run_id: str, day: int | None = None) -> SnapshotPage:
    # Find the result file from meta
    meta_path = Path(f"data/sim_results/{run_id}.meta.json")
    if not meta_path.exists():
        raise HTTPException(status_code=404, detail=f"Run {run_id} not found")

    import json

    meta = json.loads(meta_path.read_text())
    records = ResultStore.load(meta["result_path"])

    if day is not None:
        records = [r for r in records if r.get("day") == day]

    return SnapshotPage(run_id=run_id, day=day, snapshots=records, total=len(records))


@router.post("/stop")
def stop_simulation(experiment_id: str) -> dict:
    raise NotImplementedError


@router.post("/replay")
def replay(experiment_id: str) -> dict:
    raise NotImplementedError
