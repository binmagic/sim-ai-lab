from __future__ import annotations

import json
from pathlib import Path

import pytest

from backend.app.config_center.schema.base import BaseSchema
from backend.app.config_center.schema.registry import SchemaRegistry


# ---------------------------------------------------------------------------
# Shared JSON fixture data
# ---------------------------------------------------------------------------

BUILDING_DATA = [
    {
        "id": "15",
        "name": "无人机组装流水线",
        "type": 2,
        "group": 3,
        "property1": "成品属性+5%",
        "property2": "舰队无人机速度+10%",
        "property3": "索敌范围+15%",
        "need_resource1": "iron:100",
        "need_resource2": "crystal:50",
        "need_resource3": None,
    },
    {
        "id": "1",
        "name": "工厂A",
        "type": 1,
        "group": 1,
        "property1": "产能+10%",
        "property2": None,
        "need_resource1": "iron:200",
        "need_resource2": None,
    },
    {
        "id": "2",
        "name": "工厂B",
        "type": 1,
        "group": 1,
        "property1": "产能+20%",
        "need_resource1": "wood:100",
    },
]

ITEM_DATA = [
    {"id": "100", "name": "铁矿石"},
    {"id": "101", "name": "晶体"},
]


class BuildingSchema(BaseSchema):
    table_name = "BuildingConfig"
    required = ["id", "name", "type", "group"]
    indexed_fields = ["group", "type"]
    aggregate_fields = {
        "properties": "property",
        "need_resources": "need_resource",
    }
    searchable_fields = ["name"]


@pytest.fixture()
def data_root(tmp_path: Path) -> Path:
    tables_dir = tmp_path / "data" / "config_tables"
    tables_dir.mkdir(parents=True)
    (tables_dir / "BuildingConfig.json").write_text(
        json.dumps(BUILDING_DATA, ensure_ascii=False)
    )
    (tables_dir / "ItemConfig.json").write_text(
        json.dumps(ITEM_DATA, ensure_ascii=False)
    )
    return tmp_path / "data"


@pytest.fixture()
def schema_registry() -> SchemaRegistry:
    reg = SchemaRegistry()
    reg.register(BuildingSchema)
    return reg
