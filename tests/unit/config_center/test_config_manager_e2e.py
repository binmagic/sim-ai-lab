from __future__ import annotations

from pathlib import Path

import pytest

from backend.app.config_center.manager.config_manager import ConfigManager
from backend.app.config_center.schema.registry import SchemaRegistry


# ---------------------------------------------------------------------------
# End-to-end: load_all → query → snapshot → replay
# ---------------------------------------------------------------------------

class TestConfigManagerE2E:
    @pytest.fixture()
    def manager(self, data_root: Path, schema_registry: SchemaRegistry) -> ConfigManager:
        mgr = ConfigManager(data_root, schema_registry=schema_registry)
        mgr.load_all()
        return mgr

    # ------------------------------------------------------------------
    # Basic queries
    # ------------------------------------------------------------------

    def test_get_by_id(self, manager: ConfigManager) -> None:
        row = manager.building.get(15)
        assert row.get("name") == "无人机组装流水线"

    def test_get_by_str_id(self, manager: ConfigManager) -> None:
        assert manager.building.get("15").id == "15"

    def test_dynamic_aggregate_properties(self, manager: ConfigManager) -> None:
        row = manager.building.get(15)
        assert row.properties == ["成品属性+5%", "舰队无人机速度+10%", "索敌范围+15%"]

    def test_dynamic_aggregate_need_resources(self, manager: ConfigManager) -> None:
        row = manager.building.get(15)
        assert row.need_resources == ["iron:100", "crystal:50"]

    def test_where_single(self, manager: ConfigManager) -> None:
        rows = manager.building.where(group=1)
        assert len(rows) == 2
        assert all(r.get("group") == 1 for r in rows)

    def test_where_multi(self, manager: ConfigManager) -> None:
        rows = manager.building.where(group=1, type=1)
        assert len(rows) == 2

    def test_search_substring(self, manager: ConfigManager) -> None:
        rows = manager.building.search(name="工厂")
        assert len(rows) == 2

    def test_item_table_accessible(self, manager: ConfigManager) -> None:
        row = manager.item.get(100)
        assert row.get("name") == "铁矿石"

    def test_table_names(self, manager: ConfigManager) -> None:
        names = manager.table_names()
        assert "BuildingConfig" in names
        assert "ItemConfig" in names

    def test_unknown_attr_raises(self, manager: ConfigManager) -> None:
        with pytest.raises(AttributeError):
            _ = manager.nonexistent_table

    # ------------------------------------------------------------------
    # Snapshot + replay
    # ------------------------------------------------------------------

    def test_snapshot_creates_files(self, manager: ConfigManager, data_root: Path) -> None:
        snap_dir = manager.snapshot("exp_001")
        assert (snap_dir / "BuildingConfig.json").exists()
        assert (snap_dir / "manifest.json").exists()

    def test_replay_matches_live(self, manager: ConfigManager) -> None:
        manager.snapshot("exp_001")
        replay = manager.for_experiment("exp_001")
        replay.load_all()

        live_row = manager.building.get(15).to_dict()
        replay_row = replay.building.get(15).to_dict()
        assert live_row == replay_row

    def test_replay_all_tables_present(self, manager: ConfigManager) -> None:
        manager.snapshot("exp_001")
        replay = manager.for_experiment("exp_001")
        replay.load_all()
        assert set(replay.table_names()) == {"BuildingConfig", "ItemConfig"}

    def test_duplicate_snapshot_raises(self, manager: ConfigManager) -> None:
        from backend.app.config_center.exceptions import SnapshotError
        manager.snapshot("exp_dup")
        with pytest.raises(SnapshotError):
            manager.snapshot("exp_dup")

    # ------------------------------------------------------------------
    # Reload
    # ------------------------------------------------------------------

    def test_reload_single_table(self, manager: ConfigManager, data_root: Path) -> None:
        import json
        # Modify one row on disk
        path = data_root / "config_tables" / "ItemConfig.json"
        path.write_text(
            json.dumps(
                [{"id": "100", "name": "金矿石"}, {"id": "101", "name": "晶体"}],
                ensure_ascii=False,
            )
        )
        manager.reload("ItemConfig")
        assert manager.item.get(100).get("name") == "金矿石"
