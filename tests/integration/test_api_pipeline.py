from __future__ import annotations

from pathlib import Path

import pytest
from httpx import AsyncClient

from app.main import app


@pytest.mark.asyncio
async def test_health():
    async with AsyncClient(app=app, base_url="http://test") as client:
        r = await client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


@pytest.mark.asyncio
async def test_simulation_run_and_analysis(tmp_path, monkeypatch):
    monkeypatch.chdir(Path(__file__).parents[2])  # repo root
    async with AsyncClient(app=app, base_url="http://test") as client:
        # Run simulation
        r = await client.post(
            "/api/simulation/run",
            json={"scenario": "configs/simulation/baseline_v1.yaml", "seed": 42, "days": 15},
        )
        assert r.status_code == 200, r.text
        sim = r.json()
        run_id = sim["run_id"]
        result_path = sim["result_path"]
        assert run_id
        assert Path(result_path).exists()

        # Get snapshots for day 7
        r2 = await client.get(f"/api/simulation/{run_id}/snapshots?day=7")
        assert r2.status_code == 200
        snaps = r2.json()
        assert snaps["total"] > 0

        # Run analysis
        r3 = await client.post(
            "/api/analysis/run",
            json={"run_id": run_id, "result_path": result_path},
        )
        assert r3.status_code == 200, r3.text
        analysis = r3.json()
        assert "economy" in analysis
        assert "growth_curve" in analysis
        assert "lifecycle" in analysis
        assert "resource_gap" in analysis
