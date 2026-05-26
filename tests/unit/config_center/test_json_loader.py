from __future__ import annotations

import json
from pathlib import Path

import pytest

from backend.app.config_center.exceptions import ConfigError, SchemaValidationError
from backend.app.config_center.loader.json_loader import JsonLoader
from backend.app.config_center.schema.base import BaseSchema
from backend.app.config_center.schema.registry import SchemaRegistry


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

class BuildingSchema(BaseSchema):
    table_name = "BuildingConfig"
    required = ["id", "name"]
    indexed_fields = ["group"]
    aggregate_fields = {"properties": "property"}


@pytest.fixture()
def config_dir(tmp_path: Path) -> Path:
    return tmp_path / "config_tables"


def write_json(directory: Path, filename: str, data: object) -> Path:
    directory.mkdir(parents=True, exist_ok=True)
    p = directory / filename
    p.write_text(json.dumps(data, ensure_ascii=False))
    return p


# ---------------------------------------------------------------------------
# discover()
# ---------------------------------------------------------------------------

class TestDiscover:
    def test_finds_json_files(self, config_dir: Path) -> None:
        write_json(config_dir, "BuildingConfig.json", [])
        write_json(config_dir, "ItemConfig.json", [])
        loader = JsonLoader(config_dir)
        names = [p.name for p in loader.discover()]
        assert set(names) == {"BuildingConfig.json", "ItemConfig.json"}

    def test_missing_dir_raises(self, tmp_path: Path) -> None:
        loader = JsonLoader(tmp_path / "nonexistent")
        with pytest.raises(ConfigError):
            loader.discover()


# ---------------------------------------------------------------------------
# load_one() – list format
# ---------------------------------------------------------------------------

class TestLoadOneListFormat:
    def test_basic_list(self, config_dir: Path) -> None:
        path = write_json(
            config_dir,
            "BuildingConfig.json",
            [{"id": "15", "name": "无人机流水线", "group": 2}],
        )
        loader = JsonLoader(config_dir)
        table = loader.load_one(path, BuildingSchema)
        assert table.name == "BuildingConfig"
        assert "15" in table.rows
        assert table.rows["15"].get("name") == "无人机流水线"

    def test_table_name_from_filename(self, config_dir: Path) -> None:
        path = write_json(config_dir, "HeroConfig.json", [{"id": "1", "name": "hero"}])
        loader = JsonLoader(config_dir)
        table = loader.load_one(path, schema=None)
        assert table.name == "HeroConfig"

    def test_schema_validation_missing_required(self, config_dir: Path) -> None:
        path = write_json(
            config_dir, "BuildingConfig.json", [{"id": "1", "group": 2}]  # missing name
        )
        loader = JsonLoader(config_dir)
        with pytest.raises(SchemaValidationError) as exc:
            loader.load_one(path, BuildingSchema)
        assert "name" in str(exc.value)


# ---------------------------------------------------------------------------
# load_one() – dict format
# ---------------------------------------------------------------------------

class TestLoadOneDictFormat:
    def test_dict_top_level(self, config_dir: Path) -> None:
        path = write_json(
            config_dir,
            "BuildingConfig.json",
            {"15": {"name": "无人机流水线"}},
        )
        loader = JsonLoader(config_dir)
        table = loader.load_one(path, schema=None)
        assert "15" in table.rows
        # Key injected as "id"
        assert table.rows["15"].id == "15"

    def test_dict_id_not_duplicated(self, config_dir: Path) -> None:
        path = write_json(
            config_dir,
            "BuildingConfig.json",
            {"99": {"name": "test", "id": "99"}},
        )
        loader = JsonLoader(config_dir)
        table = loader.load_one(path, schema=None)
        assert table.rows["99"].id == "99"


# ---------------------------------------------------------------------------
# load_one() – bad formats
# ---------------------------------------------------------------------------

class TestLoadOneBadFormats:
    def test_non_dict_list_element(self, config_dir: Path) -> None:
        path = write_json(config_dir, "X.json", ["not_a_dict"])
        loader = JsonLoader(config_dir)
        with pytest.raises(ConfigError):
            loader.load_one(path)

    def test_non_dict_dict_value(self, config_dir: Path) -> None:
        path = write_json(config_dir, "X.json", {"1": "scalar"})
        loader = JsonLoader(config_dir)
        with pytest.raises(ConfigError):
            loader.load_one(path)

    def test_unsupported_root_type(self, config_dir: Path) -> None:
        path = write_json(config_dir, "X.json", 42)
        loader = JsonLoader(config_dir)
        with pytest.raises(ConfigError):
            loader.load_one(path)


# ---------------------------------------------------------------------------
# load_all()
# ---------------------------------------------------------------------------

class TestLoadAll:
    def test_loads_multiple_tables(self, config_dir: Path) -> None:
        write_json(config_dir, "BuildingConfig.json", [{"id": "1", "name": "b"}])
        write_json(config_dir, "ItemConfig.json", [{"id": "2", "name": "i"}])

        reg = SchemaRegistry()
        reg.register(BuildingSchema)

        loader = JsonLoader(config_dir)
        tables = loader.load_all(reg)
        assert set(tables) == {"BuildingConfig", "ItemConfig"}
