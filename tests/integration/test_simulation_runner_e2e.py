from __future__ import annotations

import hashlib
from pathlib import Path

import pytest

from app.simulator.runners.simulation_runner import SimulationRunner
from app.analysis.service import AnalysisService


SCENARIO = Path("configs/simulation/baseline_v1.yaml")


def test_runner_produces_result(tmp_path, monkeypatch):
    monkeypatch.chdir(Path(__file__).parents[2])  # repo root
    result = SimulationRunner().run(SCENARIO, days=30, seed=42)
    assert result.run_id
    assert result.days == 30
    assert result.snapshot_count == result.population_size * 30
    assert Path(result.result_path).exists()


def test_determinism_same_seed(tmp_path, monkeypatch):
    monkeypatch.chdir(Path(__file__).parents[2])
    r1 = SimulationRunner().run(SCENARIO, days=10, seed=77)
    r2 = SimulationRunner().run(SCENARIO, days=10, seed=77)
    h1 = hashlib.md5(Path(r1.result_path).read_bytes()).hexdigest()
    h2 = hashlib.md5(Path(r2.result_path).read_bytes()).hexdigest()
    assert h1 == h2


def test_different_seeds_differ(tmp_path, monkeypatch):
    monkeypatch.chdir(Path(__file__).parents[2])
    r1 = SimulationRunner().run(SCENARIO, days=10, seed=1)
    r2 = SimulationRunner().run(SCENARIO, days=10, seed=2)
    h1 = hashlib.md5(Path(r1.result_path).read_bytes()).hexdigest()
    h2 = hashlib.md5(Path(r2.result_path).read_bytes()).hexdigest()
    assert h1 != h2


def test_all_4_analyzers_run(tmp_path, monkeypatch):
    monkeypatch.chdir(Path(__file__).parents[2])
    result = SimulationRunner().run(SCENARIO, days=30, seed=42)
    report = AnalysisService().run(result.run_id, result.result_path)
    assert report.economy.experiment_id == result.run_id
    assert report.growth_curve.avg_final_level > 0
    assert 0.0 <= report.lifecycle.d1 <= 1.0
    assert report.resource_gap.deficit_rate >= 0.0


def test_lifecycle_report_has_retention(tmp_path, monkeypatch):
    monkeypatch.chdir(Path(__file__).parents[2])
    result = SimulationRunner().run(SCENARIO, days=30, seed=99)
    report = AnalysisService().run(result.run_id, result.result_path)
    lc = report.lifecycle
    # D-retention monotone: d1 >= d7 >= d14 >= d30
    assert lc.d1 >= lc.d7 >= lc.d14 >= lc.d30
