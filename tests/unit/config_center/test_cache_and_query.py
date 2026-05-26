from __future__ import annotations

import pytest

from backend.app.config_center.cache.runtime_cache import RuntimeCache
from backend.app.config_center.exceptions import IndexNotFoundError, RowNotFoundError
from backend.app.config_center.index.index_manager import IndexManager
from backend.app.config_center.models.config_row import ConfigRow
from backend.app.config_center.models.config_table import ConfigTable
from backend.app.config_center.query.query_engine import QueryEngine
from backend.app.config_center.schema.base import BaseSchema


# ---------------------------------------------------------------------------
# Shared fixtures
# ---------------------------------------------------------------------------

class BuildingSchema(BaseSchema):
    table_name = "BuildingConfig"
    required = ["id", "name"]
    indexed_fields = ["group", "type"]
    aggregate_fields = {}
    searchable_fields = ["name"]


SAMPLE_DATA = [
    {"id": "1",  "name": "工厂A",   "group": 1, "type": 2, "product": "铁矿"},
    {"id": "2",  "name": "工厂B",   "group": 2, "type": 2, "product": "战船"},
    {"id": "3",  "name": "研究院",  "group": 2, "type": 3, "product": "科研"},
    {"id": "15", "name": "无人机流水线", "group": 3, "type": 2, "product": "无人机"},
]


def make_engine() -> tuple[QueryEngine, RuntimeCache]:
    rows = {r["id"]: ConfigRow(r, "BuildingConfig", {}) for r in SAMPLE_DATA}
    table = ConfigTable("BuildingConfig", rows)
    index = IndexManager(table, ["group", "type"])
    cache = RuntimeCache()
    engine = QueryEngine(table, index, BuildingSchema, cache)
    return engine, cache


# ---------------------------------------------------------------------------
# RuntimeCache
# ---------------------------------------------------------------------------

class TestRuntimeCache:
    def test_miss_returns_none(self) -> None:
        c = RuntimeCache()
        assert c.get("T", "where", {"group": 1}) is None

    def test_put_and_hit(self) -> None:
        c = RuntimeCache()
        c.put("T", "where", {"group": 1}, [])
        assert c.get("T", "where", {"group": 1}) == []

    def test_kwargs_order_independent(self) -> None:
        c = RuntimeCache()
        c.put("T", "where", {"a": 1, "b": 2}, [])
        assert c.get("T", "where", {"b": 2, "a": 1}) == []

    def test_invalidate_table(self) -> None:
        c = RuntimeCache()
        c.put("A", "where", {}, [])
        c.put("B", "where", {}, [])
        c.invalidate("A")
        assert c.get("A", "where", {}) is None
        assert c.get("B", "where", {}) == []

    def test_invalidate_all(self) -> None:
        c = RuntimeCache()
        c.put("A", "where", {}, [])
        c.invalidate()
        assert c.get("A", "where", {}) is None

    def test_lru_eviction(self) -> None:
        c = RuntimeCache(maxsize=2)
        c.put("T", "where", {"x": 1}, [])
        c.put("T", "where", {"x": 2}, [])
        c.put("T", "where", {"x": 3}, [])  # evicts x=1
        assert c.get("T", "where", {"x": 1}) is None
        assert c.get("T", "where", {"x": 2}) is not None


# ---------------------------------------------------------------------------
# QueryEngine
# ---------------------------------------------------------------------------

class TestQueryEngineGet:
    def test_get_by_str(self) -> None:
        eng, _ = make_engine()
        row = eng.get("15")
        assert row.get("name") == "无人机流水线"

    def test_get_by_int(self) -> None:
        eng, _ = make_engine()
        assert eng.get(15).id == "15"

    def test_get_missing_raises(self) -> None:
        eng, _ = make_engine()
        with pytest.raises(RowNotFoundError):
            eng.get(999)

    def test_get_or_none(self) -> None:
        eng, _ = make_engine()
        assert eng.get_or_none(0) is None


class TestQueryEngineWhere:
    def test_single_condition(self) -> None:
        eng, _ = make_engine()
        result = eng.where(group=2)
        assert len(result) == 2
        assert all(r.get("group") == 2 for r in result)

    def test_multi_condition(self) -> None:
        eng, _ = make_engine()
        result = eng.where(group=2, type=2)
        assert len(result) == 1
        assert result[0].id == "2"

    def test_empty_result(self) -> None:
        eng, _ = make_engine()
        assert eng.where(group=99) == []

    def test_no_index_raises(self) -> None:
        eng, _ = make_engine()
        with pytest.raises(IndexNotFoundError):
            eng.where(product="铁矿")

    def test_cache_hit(self) -> None:
        eng, cache = make_engine()
        first = eng.where(group=1)
        second = eng.where(group=1)
        assert first is second  # same list object from cache


class TestQueryEngineSearch:
    def test_substring_match(self) -> None:
        eng, _ = make_engine()
        result = eng.search(name="工厂")
        assert len(result) == 2

    def test_no_match(self) -> None:
        eng, _ = make_engine()
        assert eng.search(name="不存在") == []

    def test_search_uses_searchable_fields_only(self) -> None:
        # "product" is not in searchable_fields of BuildingSchema → no match via product
        eng, _ = make_engine()
        result = eng.search(product="战船")
        assert result == []

    def test_all_and_count(self) -> None:
        eng, _ = make_engine()
        assert eng.count() == 4
        assert len(eng.all()) == 4
