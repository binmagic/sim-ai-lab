from __future__ import annotations

from typing import Any, ClassVar

from ..exceptions import SchemaValidationError


class BaseSchema:
    """Base class for all table schemas.

    Subclass example::

        class BuildingSchema(BaseSchema):
            table_name = "BuildingConfig"
            required = ["id", "name", "type", "group"]
            indexed_fields = ["group", "type"]
            aggregate_fields = {
                "properties": "property",
                "need_resources": "need_resource",
            }
            searchable_fields = ["name"]
    """

    table_name: ClassVar[str] = ""
    primary_key: ClassVar[str] = "id"
    required: ClassVar[list[str]] = ["id"]
    indexed_fields: ClassVar[list[str]] = []
    aggregate_fields: ClassVar[dict[str, str]] = {}
    searchable_fields: ClassVar[list[str]] = []
    # When True, ConfigRow will also auto-detect stem+N keys not listed above.
    auto_aggregate: ClassVar[bool] = False

    @classmethod
    def validate_row(cls, raw: dict[str, Any], row_id: str | None = None) -> None:
        """Raise SchemaValidationError if any required field is absent."""
        missing = [f for f in cls.required if f not in raw]
        if missing:
            raise SchemaValidationError(cls.table_name, row_id, missing)


class _DefaultSchema(BaseSchema):
    """Fallback schema when no schema is registered for a table."""

    table_name = "__default__"
    required = ["id"]
