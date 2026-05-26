from __future__ import annotations

import json
import tempfile
from pathlib import Path

import pytest

from app.simulator.collectors.daily_snapshot import DailySnapshot
from app.simulator.results.result_store import ResultStore


def _make_snapshots(n: int = 5) -> list[DailySnapshot]:
    return [
        DailySnapshot(
            day=i + 1,
            agent_id=f"p{i:05d}",
            active=True,
            gold=100.0,
            diamond=0.0,
            gold_income=50.0,
            gold_cost=37.5,
            net_output=12.5,
            inflation_rate=0.25,
            level=3,
            combat_power=150.0,
            total_exp=2000.0,
            stage="growth",
            content_completion_rate=0.1,
            graduation_days=110.0,
        )
        for i in range(n)
    ]


def test_parquet_round_trip(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    store = ResultStore()
    snaps = _make_snapshots(10)
    rpath, _ = store.save(snaps, "test_run", fmt="parquet")
    loaded = ResultStore.load(rpath)
    assert len(loaded) == 10
    assert loaded[0]["agent_id"] == "p00000"


def test_jsonl_round_trip(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    store = ResultStore()
    snaps = _make_snapshots(5)
    rpath, _ = store.save(snaps, "test_run2", fmt="jsonl")
    loaded = ResultStore.load(rpath)
    assert len(loaded) == 5
    assert loaded[0]["stage"] == "growth"


def test_meta_json_written(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    store = ResultStore()
    _, meta = store.save(_make_snapshots(3), "meta_run", fmt="jsonl")
    data = json.loads(meta.read_text())
    assert data["run_id"] == "meta_run"
    assert data["snapshot_count"] == 3
