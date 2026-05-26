from __future__ import annotations

import json
from pathlib import Path

import pytest

from backend.app.config_center.exceptions import ConfigError, SnapshotError
from backend.app.config_center.snapshot.snapshot_manager import SnapshotManager
from backend.app.config_center.version.version_manager import VersionManager


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture()
def source_root(tmp_path: Path) -> Path:
    src = tmp_path / "config_tables"
    src.mkdir()
    (src / "BuildingConfig.json").write_text(
        json.dumps([{"id": "1", "name": "工厂A"}], ensure_ascii=False)
    )
    (src / "ItemConfig.json").write_text(
        json.dumps([{"id": "2", "name": "铁矿石"}], ensure_ascii=False)
    )
    return src


@pytest.fixture()
def snap_root(tmp_path: Path) -> Path:
    return tmp_path / "snapshots"


# ---------------------------------------------------------------------------
# SnapshotManager
# ---------------------------------------------------------------------------

class TestSnapshotManager:
    def test_create_copies_json_files(self, source_root: Path, snap_root: Path) -> None:
        sm = SnapshotManager(snap_root)
        snap_dir = sm.create("exp_001", source_root)
        assert (snap_dir / "BuildingConfig.json").exists()
        assert (snap_dir / "ItemConfig.json").exists()

    def test_manifest_created(self, source_root: Path, snap_root: Path) -> None:
        sm = SnapshotManager(snap_root)
        snap_dir = sm.create("exp_001", source_root)
        manifest = json.loads((snap_dir / "manifest.json").read_text())
        assert manifest["experiment_id"] == "exp_001"
        assert "BuildingConfig.json" in manifest["table_files"]
        assert "created_at" in manifest

    def test_load_returns_correct_path(self, source_root: Path, snap_root: Path) -> None:
        sm = SnapshotManager(snap_root)
        sm.create("exp_001", source_root)
        assert sm.load("exp_001") == snap_root / "exp_001"

    def test_load_missing_raises(self, snap_root: Path) -> None:
        sm = SnapshotManager(snap_root)
        with pytest.raises(SnapshotError):
            sm.load("nonexistent")

    def test_exists(self, source_root: Path, snap_root: Path) -> None:
        sm = SnapshotManager(snap_root)
        assert not sm.exists("exp_001")
        sm.create("exp_001", source_root)
        assert sm.exists("exp_001")

    def test_list(self, source_root: Path, snap_root: Path) -> None:
        sm = SnapshotManager(snap_root)
        sm.create("exp_001", source_root)
        sm.create("exp_002", source_root)
        assert set(sm.list()) == {"exp_001", "exp_002"}

    def test_create_missing_source_raises(self, snap_root: Path) -> None:
        sm = SnapshotManager(snap_root)
        with pytest.raises(SnapshotError):
            sm.create("exp_001", snap_root / "nonexistent_source")

    def test_duplicate_create_raises(self, source_root: Path, snap_root: Path) -> None:
        sm = SnapshotManager(snap_root)
        sm.create("exp_001", source_root)
        with pytest.raises(SnapshotError):
            sm.create("exp_001", source_root)


# ---------------------------------------------------------------------------
# VersionManager
# ---------------------------------------------------------------------------

class TestVersionManager:
    def test_register_and_resolve(self, snap_root: Path) -> None:
        snap_root.mkdir(parents=True, exist_ok=True)
        vm = VersionManager(snap_root)
        vm.register("exp_001", snap_root / "exp_001")
        assert vm.resolve("exp_001") == snap_root / "exp_001"

    def test_persisted_across_instances(self, snap_root: Path) -> None:
        snap_root.mkdir(parents=True, exist_ok=True)
        vm1 = VersionManager(snap_root)
        vm1.register("exp_001", snap_root / "exp_001")

        vm2 = VersionManager(snap_root)  # new instance, reads from disk
        assert vm2.resolve("exp_001") == snap_root / "exp_001"

    def test_duplicate_register_raises(self, snap_root: Path) -> None:
        snap_root.mkdir(parents=True, exist_ok=True)
        vm = VersionManager(snap_root)
        vm.register("exp_001", snap_root / "exp_001")
        with pytest.raises(ConfigError):
            vm.register("exp_001", snap_root / "exp_001_v2")

    def test_resolve_missing_raises(self, snap_root: Path) -> None:
        snap_root.mkdir(parents=True, exist_ok=True)
        vm = VersionManager(snap_root)
        with pytest.raises(SnapshotError):
            vm.resolve("nonexistent")

    def test_all(self, snap_root: Path) -> None:
        snap_root.mkdir(parents=True, exist_ok=True)
        vm = VersionManager(snap_root)
        vm.register("a", snap_root / "a")
        vm.register("b", snap_root / "b")
        assert set(vm.all()) == {"a", "b"}
