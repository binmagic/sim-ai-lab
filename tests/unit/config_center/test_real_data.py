"""
Integration tests against the real data/config_tables/ JSON files.

These tests load actual game config data and verify:
- row counts and required fields
- index queries return correct subsets
- dynamic field aggregation on real data
- cross-table referential assumptions
"""
from __future__ import annotations

from pathlib import Path

import pytest

from backend.app.config_center.manager.config_manager import ConfigManager
from backend.app.config_center.exceptions import RowNotFoundError, IndexNotFoundError
from backend.app.config_center.schema.base import BaseSchema
from backend.app.config_center.schema.registry import SchemaRegistry


# ---------------------------------------------------------------------------
# Schemas for tables that need where() / search() / aggregation
# ---------------------------------------------------------------------------

class BuildingSchema(BaseSchema):
    table_name = "BuildingConfig"
    required = ["id", "name", "type", "group"]
    indexed_fields = ["group", "type", "detail_type", "season"]
    aggregate_fields = {
        # "property2".."property6" share the stem "property" (numeric suffix 2..6)
        "property_slots": "property",
        # "need_resource2".."need_resource8" share the stem "need_resource"
        "need_resource_list": "need_resource",
    }
    searchable_fields = ["name", "desc"]


class BuildingLevelupSchema(BaseSchema):
    table_name = "BuildingLevelupConfig"
    required = ["id", "build_id", "build_lv"]
    indexed_fields = ["build_id", "build_lv"]


class FurnitureSchema(BaseSchema):
    table_name = "FurnitureConfig"
    required = ["id", "furniture_name", "build_id"]
    indexed_fields = ["build_id", "position"]
    searchable_fields = ["furniture_name"]


class FurnitureLevelupSchema(BaseSchema):
    table_name = "FurnitureLevelupConfig"
    required = ["id", "furniture_lv"]
    indexed_fields = ["furniture_lv"]


class GoodsSchema(BaseSchema):
    table_name = "GoodsConfig"
    required = ["id", "chinese_name", "type"]
    indexed_fields = ["type", "quality", "is_show"]
    searchable_fields = ["chinese_name"]


class ItemSchema(BaseSchema):
    table_name = "ItemConfig"
    required = ["id", "chinese_name", "function_type"]
    indexed_fields = ["function_type", "bag_type", "color"]
    searchable_fields = ["chinese_name"]


class ChapterSchema(BaseSchema):
    table_name = "ChapterConfig"
    required = ["id", "name", "base_lv"]
    indexed_fields = ["base_lv"]


class WorkqueueSchema(BaseSchema):
    table_name = "WorkqueueConfig"
    required = ["id", "group", "type"]
    indexed_fields = ["group", "type", "is_free"]


# ---------------------------------------------------------------------------
# Shared fixture
# ---------------------------------------------------------------------------

REPO_ROOT = Path(__file__).parents[3]  # sim-ai-lab/


@pytest.fixture(scope="module")
def mgr() -> ConfigManager:
    registry = SchemaRegistry()
    for schema in [
        BuildingSchema, BuildingLevelupSchema,
        FurnitureSchema, FurnitureLevelupSchema,
        GoodsSchema, ItemSchema, ChapterSchema, WorkqueueSchema,
    ]:
        registry.register(schema)

    m = ConfigManager(REPO_ROOT / "data", schema_registry=registry)
    m.load_all()
    return m


# ---------------------------------------------------------------------------
# BuildingConfig
# ---------------------------------------------------------------------------

class TestBuildingConfig:
    def test_row_count(self, mgr: ConfigManager) -> None:
        assert mgr.building.count() == 37

    def test_all_tables_loaded(self, mgr: ConfigManager) -> None:
        expected = {
            "BuildingConfig", "BuildingLevelupConfig",
            "FurnitureConfig", "FurnitureLevelupConfig",
            "GoodsConfig", "ItemConfig", "ChapterConfig", "WorkqueueConfig",
        }
        assert expected.issubset(set(mgr.table_names()))

    def test_get_by_int_id(self, mgr: ConfigManager) -> None:
        row = mgr.building.get(1)
        assert row.get("name") == "聚变能源核心"

    def test_get_by_str_id(self, mgr: ConfigManager) -> None:
        assert mgr.building.get("15").get("name") == "无人机组装流水线"

    def test_get_missing_raises(self, mgr: ConfigManager) -> None:
        with pytest.raises(RowNotFoundError):
            mgr.building.get(9999)

    def test_where_group_1_has_six(self, mgr: ConfigManager) -> None:
        rows = mgr.building.where(group=1)
        assert len(rows) == 6
        assert all(r.get("group") == 1 for r in rows)

    def test_where_group_2_has_ten(self, mgr: ConfigManager) -> None:
        rows = mgr.building.where(group=2)
        assert len(rows) == 10

    def test_where_group_5_has_eleven(self, mgr: ConfigManager) -> None:
        rows = mgr.building.where(group=5)
        assert len(rows) == 11

    def test_where_type_matches_group(self, mgr: ConfigManager) -> None:
        # type and group distributions are identical in the real data
        assert len(mgr.building.where(type=1)) == 6
        assert len(mgr.building.where(type=5)) == 11

    def test_where_multi_condition(self, mgr: ConfigManager) -> None:
        # id=15 is group=2, type=2
        rows = mgr.building.where(group=2, type=2)
        ids = {r.id for r in rows}
        assert "15" in ids

    def test_where_nonexistent_value_returns_empty(self, mgr: ConfigManager) -> None:
        assert mgr.building.where(group=99) == []

    def test_where_unindexed_field_raises(self, mgr: ConfigManager) -> None:
        with pytest.raises(IndexNotFoundError):
            mgr.building.where(name="聚变能源核心")

    def test_search_by_name(self, mgr: ConfigManager) -> None:
        rows = mgr.building.search(name="船坞")
        assert len(rows) == 4  # 零重力装配船坞 A/B/C/D
        assert all("船坞" in r.get("name") for r in rows)

    def test_search_single_character(self, mgr: ConfigManager) -> None:
        rows = mgr.building.search(name="仓库")
        assert len(rows) >= 2

    def test_search_no_match(self, mgr: ConfigManager) -> None:
        assert mgr.building.search(name="___不存在___") == []

    def test_required_fields_present(self, mgr: ConfigManager) -> None:
        for row in mgr.building.all():
            assert row.id
            assert row.get("name")
            assert row.get("type") is not None
            assert row.get("group") is not None

    def test_level_limit_positive(self, mgr: ConfigManager) -> None:
        for row in mgr.building.all():
            assert row.get("level_limit", 0) > 0

    def test_building_property_fields(self, mgr: ConfigManager) -> None:
        # BuildingConfig uses two different stems: "building_property" (first slot)
        # and "property2".."property6" (subsequent slots) — they cannot be unified
        # into one aggregate. Verify direct field access works.
        row = mgr.building.get(1)
        assert row.get("building_property") == "护盾回充+15%"
        assert row.get("property2") == "能耗惩罚-10%"
        assert row.get("property3") == "战船携带上限提升"

    def test_property2_to_6_aggregation(self, mgr: ConfigManager) -> None:
        # Schema declares aggregate_fields={"properties": "building_property"}
        # which only matches the single "building_property" field (no numeric suffix),
        # so the list is empty — correct behaviour for this stem.
        # The "property" stem (property2..6) IS aggregatable separately.
        row = mgr.building.get(1)
        # Directly verify the numeric-suffix fields via aggregate stem "property"
        # by constructing a one-off row with the right spec
        from backend.app.config_center.models.config_row import ConfigRow
        raw = {k: v for k, v in row._raw.items()}  # type: ignore[attr-defined]
        agg_row = ConfigRow(raw, "BuildingConfig", {"property_slots": "property"})
        slots = agg_row.property_slots
        assert isinstance(slots, list)
        # property2/3/4 are meaningful; property5/6 are "无" (truthy) so included
        assert len(slots) >= 3

    def test_aggregation_skips_zero_need_resources(self, mgr: ConfigManager) -> None:
        # id=1 only need_resources is non-zero; need_resource2..8 are 0
        row = mgr.building.get(1)
        resources = row.need_resource_list
        assert isinstance(resources, list)
        # 0 is falsy so the aggregation stem "need_resource" collects
        # need_resource2..8; only need_resources is a special key that
        # doesn't match the stem pattern exactly — verify list is not
        # wrongly populated with zeros
        assert all(v != 0 for v in resources)

    def test_drone_assembly_line(self, mgr: ConfigManager) -> None:
        row = mgr.building.get(15)
        assert row.get("name") == "无人机组装流水线"
        assert row.get("group") == 2
        assert row.get("type") == 2

    def test_season_all_buildings_are_season_1(self, mgr: ConfigManager) -> None:
        rows = mgr.building.where(season=1)
        assert len(rows) == 37


# ---------------------------------------------------------------------------
# BuildingLevelupConfig
# ---------------------------------------------------------------------------

class TestBuildingLevelupConfig:
    def test_row_count(self, mgr: ConfigManager) -> None:
        assert mgr.building_levelup.count() == 28

    def test_get_first_row(self, mgr: ConfigManager) -> None:
        row = mgr.building_levelup.get(1)
        assert row.get("build_id") == 1
        assert row.get("build_lv") == 1

    def test_where_build_id_1(self, mgr: ConfigManager) -> None:
        # All 28 rows reference build_id=1 in current data
        rows = mgr.building_levelup.where(build_id=1)
        assert len(rows) == 28

    def test_build_lv_range(self, mgr: ConfigManager) -> None:
        lvs = sorted(int(r.get("build_lv")) for r in mgr.building_levelup.all())
        assert lvs[0] == 1
        assert lvs[-1] == 28

    def test_power_positive(self, mgr: ConfigManager) -> None:
        for row in mgr.building_levelup.all():
            assert row.get("power", 0) > 0


# ---------------------------------------------------------------------------
# FurnitureConfig
# ---------------------------------------------------------------------------

class TestFurnitureConfig:
    def test_row_count(self, mgr: ConfigManager) -> None:
        assert mgr.furniture.count() == 368

    def test_get_first_furniture(self, mgr: ConfigManager) -> None:
        row = mgr.furniture.get(1)
        assert row.get("furniture_name") == "环形操作台"
        assert row.get("build_id") == 1

    def test_each_building_has_furniture(self, mgr: ConfigManager) -> None:
        # There are 37 buildings; FurnitureConfig has entries for build_id 1..37+
        build_ids = {r.get("build_id") for r in mgr.furniture.all()}
        # All 37 buildings in BuildingConfig should appear in furniture
        for building in mgr.building.all():
            assert int(building.id) in build_ids, (
                f"Building id={building.id} ({building.get('name')}) "
                f"has no furniture entry"
            )

    def test_search_furniture_by_name(self, mgr: ConfigManager) -> None:
        rows = mgr.furniture.search(furniture_name="操作台")
        assert len(rows) >= 1

    def test_where_by_position(self, mgr: ConfigManager) -> None:
        rows = mgr.furniture.where(position=1)
        assert len(rows) >= 1
        assert all(r.get("position") == 1 for r in rows)


# ---------------------------------------------------------------------------
# FurnitureLevelupConfig
# ---------------------------------------------------------------------------

class TestFurnitureLevelupConfig:
    def test_row_count(self, mgr: ConfigManager) -> None:
        assert mgr.furniture_levelup.count() == 126

    def test_lv_range(self, mgr: ConfigManager) -> None:
        lvs = sorted(int(r.get("furniture_lv")) for r in mgr.furniture_levelup.all())
        assert lvs[0] == 1
        assert lvs[-1] == 126

    def test_get_level_1(self, mgr: ConfigManager) -> None:
        row = mgr.furniture_levelup.get(1)
        assert row.get("furniture_lv") == 1

    def test_where_level(self, mgr: ConfigManager) -> None:
        rows = mgr.furniture_levelup.where(furniture_lv=10)
        assert len(rows) == 1
        assert rows[0].get("furniture_lv") == 10


# ---------------------------------------------------------------------------
# GoodsConfig
# ---------------------------------------------------------------------------

class TestGoodsConfig:
    def test_row_count(self, mgr: ConfigManager) -> None:
        assert mgr.goods.count() == 40

    def test_get_star_diamond(self, mgr: ConfigManager) -> None:
        row = mgr.goods.get(101001)
        assert row.get("chinese_name") == "星钻"

    def test_where_type_0(self, mgr: ConfigManager) -> None:
        rows = mgr.goods.where(type=0)
        assert len(rows) == 21

    def test_where_type_1(self, mgr: ConfigManager) -> None:
        rows = mgr.goods.where(type=1)
        assert len(rows) == 7

    def test_where_quality_5_is_premium(self, mgr: ConfigManager) -> None:
        rows = mgr.goods.where(quality=5)
        assert len(rows) == 12
        assert all(r.get("quality") == 5 for r in rows)

    def test_search_by_chinese_name(self, mgr: ConfigManager) -> None:
        rows = mgr.goods.search(chinese_name="星")
        assert len(rows) >= 1
        assert any(r.get("chinese_name") == "星钻" for r in rows)

    def test_required_fields(self, mgr: ConfigManager) -> None:
        for row in mgr.goods.all():
            assert row.id
            assert row.get("chinese_name")
            assert row.get("type") is not None


# ---------------------------------------------------------------------------
# ItemConfig
# ---------------------------------------------------------------------------

class TestItemConfig:
    def test_row_count(self, mgr: ConfigManager) -> None:
        assert mgr.item.count() == 58

    def test_get_small_food_pack(self, mgr: ConfigManager) -> None:
        row = mgr.item.get(10101001)
        assert row.get("chinese_name") == "食材资源包(小)"

    def test_food_pack_series(self, mgr: ConfigManager) -> None:
        names = {
            "10101001": "食材资源包(小)",
            "10101002": "食材资源包(中)",
            "10101003": "食材资源包(大)",
            "10101004": "食材资源包(超大)",
        }
        for id_, expected_name in names.items():
            assert mgr.item.get(id_).get("chinese_name") == expected_name

    def test_metal_pack_series(self, mgr: ConfigManager) -> None:
        row = mgr.item.get(10102001)
        assert "金属" in row.get("chinese_name", "")

    def test_where_bag_type_1(self, mgr: ConfigManager) -> None:
        rows = mgr.item.where(bag_type=1)
        assert len(rows) == 21

    def test_where_bag_type_2(self, mgr: ConfigManager) -> None:
        rows = mgr.item.where(bag_type=2)
        assert len(rows) == 16

    def test_where_color_5(self, mgr: ConfigManager) -> None:
        rows = mgr.item.where(color=5)
        assert len(rows) == 25

    def test_search_resource_pack(self, mgr: ConfigManager) -> None:
        rows = mgr.item.search(chinese_name="资源包")
        assert len(rows) >= 4

    def test_all_items_have_icon(self, mgr: ConfigManager) -> None:
        for row in mgr.item.all():
            assert row.get("icon"), f"Item {row.id} missing icon"


# ---------------------------------------------------------------------------
# ChapterConfig
# ---------------------------------------------------------------------------

class TestChapterConfig:
    def test_row_count(self, mgr: ConfigManager) -> None:
        assert mgr.chapter.count() == 6

    def test_chapters_in_order(self, mgr: ConfigManager) -> None:
        ids = sorted(int(r.id) for r in mgr.chapter.all())
        assert ids == [1, 2, 3, 4, 5, 6]

    def test_base_lv_ascending(self, mgr: ConfigManager) -> None:
        rows = sorted(mgr.chapter.all(), key=lambda r: int(r.id))
        lvs = [r.get("base_lv") for r in rows]
        assert lvs == sorted(lvs)

    def test_chapter_1_base_lv(self, mgr: ConfigManager) -> None:
        assert mgr.chapter.get(1).get("base_lv") == 1

    def test_chapter_6_base_lv(self, mgr: ConfigManager) -> None:
        assert mgr.chapter.get(6).get("base_lv") == 5

    def test_where_base_lv_2(self, mgr: ConfigManager) -> None:
        rows = mgr.chapter.where(base_lv=2)
        assert len(rows) == 2

    def test_all_chapters_have_reward(self, mgr: ConfigManager) -> None:
        for row in mgr.chapter.all():
            assert row.get("reward"), f"Chapter {row.id} missing reward"

    def test_all_chapters_have_quest_list(self, mgr: ConfigManager) -> None:
        for row in mgr.chapter.all():
            quest = row.get("quest")
            assert isinstance(quest, list) and len(quest) > 0, (
                f"Chapter {row.id} quest should be a non-empty list"
            )


# ---------------------------------------------------------------------------
# WorkqueueConfig
# ---------------------------------------------------------------------------

class TestWorkqueueConfig:
    def test_row_count(self, mgr: ConfigManager) -> None:
        assert mgr.workqueue.count() == 6

    def test_three_groups(self, mgr: ConfigManager) -> None:
        for group in [1, 2, 3]:
            rows = mgr.workqueue.where(group=group)
            assert len(rows) == 2, f"group={group} should have 2 rows"

    def test_each_group_has_free_and_paid(self, mgr: ConfigManager) -> None:
        for group in [1, 2, 3]:
            rows = mgr.workqueue.where(group=group)
            free_flags = sorted(r.get("is_free") for r in rows)
            assert free_flags == [0, 1], (
                f"group={group} should have one free (is_free=1) and one paid (is_free=0) row"
            )

    def test_where_is_free(self, mgr: ConfigManager) -> None:
        free_rows = mgr.workqueue.where(is_free=1)
        assert len(free_rows) == 3

    def test_where_type_0(self, mgr: ConfigManager) -> None:
        assert len(mgr.workqueue.where(type=0)) == 6
