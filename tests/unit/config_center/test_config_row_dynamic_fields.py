from __future__ import annotations

import pytest

from backend.app.config_center.models.config_row import ConfigRow
from backend.app.config_center.models.config_table import ConfigTable


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def make_building_row(id_: int = 15) -> ConfigRow:
    raw = {
        "id": str(id_),
        "name": "无人机组装流水线",
        "type": 2,
        "group": 3,
        "property1": "成品属性+5%",
        "property2": "舰队无人机速度+10%",
        "property3": "索敌范围+15%",
        "need_resource1": "iron:100",
        "need_resource2": "crystal:50",
        "need_resource3": None,  # empty – should be skipped
    }
    aggregate_specs = {"properties": "property", "need_resources": "need_resource"}
    return ConfigRow(raw, "BuildingConfig", aggregate_specs)


# ---------------------------------------------------------------------------
# ConfigRow – aggregate fields
# ---------------------------------------------------------------------------

class TestConfigRowAggregation:
    def test_properties_order(self) -> None:
        row = make_building_row()
        assert row.properties == ["成品属性+5%", "舰队无人机速度+10%", "索敌范围+15%"]

    def test_empty_values_skipped(self) -> None:
        row = make_building_row()
        # need_resource3 is None → skipped
        assert row.need_resources == ["iron:100", "crystal:50"]

    def test_raw_field_still_accessible(self) -> None:
        row = make_building_row()
        assert row.property1 == "成品属性+5%"
        assert row["property1"] == "成品属性+5%"

    def test_id_property(self) -> None:
        row = make_building_row(15)
        assert row.id == "15"

    def test_get_with_default(self) -> None:
        row = make_building_row()
        assert row.get("unknown", "fallback") == "fallback"

    def test_missing_attr_raises(self) -> None:
        row = make_building_row()
        with pytest.raises(AttributeError):
            _ = row.no_such_field

    def test_missing_key_raises(self) -> None:
        row = make_building_row()
        with pytest.raises(KeyError):
            _ = row["no_such_key"]

    def test_immutable(self) -> None:
        row = make_building_row()
        with pytest.raises(AttributeError):
            row.name = "hacked"  # type: ignore[misc]

    def test_to_dict_includes_aggregates(self) -> None:
        row = make_building_row()
        d = row.to_dict()
        assert "properties" in d
        assert "need_resources" in d
        assert d["properties"] == ["成品属性+5%", "舰队无人机速度+10%", "索敌范围+15%"]

    def test_aggregate_large_indices_sorted(self) -> None:
        raw = {
            "id": "1",
            "property10": "last",
            "property2": "second",
            "property1": "first",
        }
        row = ConfigRow(raw, "T", {"properties": "property"})
        assert row.properties == ["first", "second", "last"]

    def test_no_aggregate_without_spec(self) -> None:
        """Without aggregate_specs the stem access must not accidentally aggregate."""
        raw = {"id": "1", "property1": "a", "property2": "b"}
        row = ConfigRow(raw, "T", {})  # no specs
        with pytest.raises(AttributeError):
            _ = row.properties


# ---------------------------------------------------------------------------
# ConfigTable
# ---------------------------------------------------------------------------

class TestConfigTable:
    def test_len_and_iteration(self) -> None:
        rows = {str(i): make_building_row(i) for i in range(1, 4)}
        table = ConfigTable("BuildingConfig", rows)
        assert len(table) == 3
        ids = [r.id for r in table]
        assert set(ids) == {"1", "2", "3"}

    def test_get_row_by_int(self) -> None:
        rows = {"15": make_building_row(15)}
        table = ConfigTable("BuildingConfig", rows)
        assert table.get_row(15) is rows["15"]
        assert table.get_row("15") is rows["15"]

    def test_get_row_missing_returns_none(self) -> None:
        table = ConfigTable("BuildingConfig", {})
        assert table.get_row(999) is None

    def test_repr(self) -> None:
        table = ConfigTable("BuildingConfig", {})
        assert "BuildingConfig" in repr(table)
