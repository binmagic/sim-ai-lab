from __future__ import annotations

import pytest

from backend.app.config_center.exceptions import ConfigError, SchemaValidationError
from backend.app.config_center.schema.base import BaseSchema
from backend.app.config_center.schema.registry import SchemaRegistry


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

class BuildingSchema(BaseSchema):
    table_name = "BuildingConfig"
    required = ["id", "name", "type", "group"]
    indexed_fields = ["group", "type"]
    aggregate_fields = {"properties": "property", "need_resources": "need_resource"}
    searchable_fields = ["name"]


class ItemSchema(BaseSchema):
    table_name = "ItemConfig"
    required = ["id", "name"]


# ---------------------------------------------------------------------------
# BaseSchema.validate_row
# ---------------------------------------------------------------------------

class TestBaseSchemaValidation:
    def test_valid_row_passes(self) -> None:
        BuildingSchema.validate_row(
            {"id": "1", "name": "foo", "type": 1, "group": 2}, row_id="1"
        )

    def test_missing_single_field_raises(self) -> None:
        with pytest.raises(SchemaValidationError) as exc:
            BuildingSchema.validate_row({"id": "1", "type": 1, "group": 2}, row_id="1")
        assert "name" in str(exc.value)
        assert "BuildingConfig" in str(exc.value)

    def test_missing_multiple_fields(self) -> None:
        with pytest.raises(SchemaValidationError) as exc:
            BuildingSchema.validate_row({"id": "1"}, row_id="1")
        err = exc.value
        assert set(err.missing) == {"name", "type", "group"}

    def test_error_contains_row_id(self) -> None:
        with pytest.raises(SchemaValidationError) as exc:
            BuildingSchema.validate_row({}, row_id="42")
        assert "42" in str(exc.value)


# ---------------------------------------------------------------------------
# SchemaRegistry
# ---------------------------------------------------------------------------

class TestSchemaRegistry:
    def test_register_and_get(self) -> None:
        reg = SchemaRegistry()
        reg.register(BuildingSchema)
        assert reg.get("BuildingConfig") is BuildingSchema

    def test_get_missing_returns_none(self) -> None:
        reg = SchemaRegistry()
        assert reg.get("NonExistent") is None

    def test_duplicate_register_raises(self) -> None:
        reg = SchemaRegistry()
        reg.register(BuildingSchema)
        with pytest.raises(ConfigError):
            reg.register(BuildingSchema)

    def test_get_or_default_returns_schema_when_registered(self) -> None:
        reg = SchemaRegistry()
        reg.register(BuildingSchema)
        assert reg.get_or_default("BuildingConfig") is BuildingSchema

    def test_get_or_default_returns_fallback(self) -> None:
        reg = SchemaRegistry()
        default = reg.get_or_default("UnknownTable")
        # Must still validate "id" as required
        default.validate_row({"id": "1"})
        with pytest.raises(SchemaValidationError):
            default.validate_row({})

    def test_all_names(self) -> None:
        reg = SchemaRegistry()
        reg.register(BuildingSchema)
        reg.register(ItemSchema)
        assert set(reg.all_names()) == {"BuildingConfig", "ItemConfig"}

    def test_register_empty_table_name_raises(self) -> None:
        class BadSchema(BaseSchema):
            table_name = ""

        reg = SchemaRegistry()
        with pytest.raises(ConfigError):
            reg.register(BadSchema)
