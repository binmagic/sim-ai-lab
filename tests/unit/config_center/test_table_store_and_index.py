from __future__ import annotations

import pytest

from backend.app.config_center.exceptions import IndexNotFoundError, TableNotFoundError
from backend.app.config_center.index.index_manager import IndexManager
from backend.app.config_center.models.config_row import ConfigRow
from backend.app.config_center.models.config_table import ConfigTable
from backend.app.config_center.store.table_store import TableStore


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def make_table(rows_data: list[dict]) -> ConfigTable:
    rows = {
        str(r["id"]): ConfigRow(r, "BuildingConfig", {})
        for r in rows_data
    }
    return ConfigTable("BuildingConfig", rows)


SAMPLE_ROWS = [
    {"id": "1", "name": "A", "group": 1, "type": 2},
    {"id": "2", "name": "B", "group": 2, "type": 2},
    {"id": "3", "name": "C", "group": 2, "type": 3},
]


# ---------------------------------------------------------------------------
# TableStore
# ---------------------------------------------------------------------------

class TestTableStore:
    def test_put_and_get(self) -> None:
        table = make_table(SAMPLE_ROWS)
        store = TableStore()
        store.put(table)
        assert store.get("BuildingConfig") is table

    def test_has(self) -> None:
        store = TableStore()
        store.put(make_table(SAMPLE_ROWS))
        assert store.has("BuildingConfig")
        assert not store.has("Unknown")

    def test_names(self) -> None:
        store = TableStore()
        store.put(make_table(SAMPLE_ROWS))
        assert "BuildingConfig" in store.names()

    def test_get_missing_raises(self) -> None:
        store = TableStore()
        with pytest.raises(TableNotFoundError):
            store.get("Nope")

    def test_clear(self) -> None:
        store = TableStore()
        store.put(make_table(SAMPLE_ROWS))
        store.clear()
        assert store.names() == []


# ---------------------------------------------------------------------------
# IndexManager
# ---------------------------------------------------------------------------

class TestIndexManager:
    def test_by_id_int_and_str(self) -> None:
        idx = IndexManager(make_table(SAMPLE_ROWS), [])
        assert idx.by_id(1) is idx.by_id("1")
        assert idx.by_id(1).get("name") == "A"

    def test_by_id_missing(self) -> None:
        idx = IndexManager(make_table(SAMPLE_ROWS), [])
        assert idx.by_id(999) is None

    def test_by_field_group(self) -> None:
        idx = IndexManager(make_table(SAMPLE_ROWS), ["group", "type"])
        result = idx.by_field("group", 2)
        assert len(result) == 2
        assert all(r.get("group") == 2 for r in result)

    def test_by_field_no_index_raises(self) -> None:
        idx = IndexManager(make_table(SAMPLE_ROWS), [])
        with pytest.raises(IndexNotFoundError) as exc:
            idx.by_field("group", 2)
        assert "group" in str(exc.value)
        assert "indexed_fields" in str(exc.value)

    def test_has_index(self) -> None:
        idx = IndexManager(make_table(SAMPLE_ROWS), ["group"])
        assert idx.has_index("group")
        assert not idx.has_index("type")

    def test_by_field_empty_result(self) -> None:
        idx = IndexManager(make_table(SAMPLE_ROWS), ["group"])
        assert idx.by_field("group", 99) == []
