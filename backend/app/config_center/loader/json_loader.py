from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from ..exceptions import ConfigError, SchemaValidationError
from ..models.config_row import ConfigRow
from ..models.config_table import ConfigTable
from ..schema.base import BaseSchema
from ..schema.registry import SchemaRegistry


class JsonLoader:
    """Loads ``*.json`` files from a directory into :class:`ConfigTable` instances.

    Supported top-level JSON shapes:

    * ``list[dict]`` – each dict is a row; primary key taken from
      ``schema.primary_key`` (default ``"id"``)
    * ``dict[str, dict]`` – keys are treated as primary key values
    """

    def __init__(self, root_dir: Path) -> None:
        self.root_dir = root_dir

    def discover(self) -> list[Path]:
        """Return all ``*.json`` files under root_dir (non-recursive), excluding manifest.json."""
        if not self.root_dir.exists():
            raise ConfigError(
                f"Config table directory does not exist: {self.root_dir}"
            )
        return sorted(p for p in self.root_dir.glob("*.json") if p.name != "manifest.json")

    def load_one(
        self,
        path: Path,
        schema: type[BaseSchema] | None = None,
    ) -> ConfigTable:
        """Load a single JSON file into a ConfigTable.

        The table name is derived from the file stem (e.g. ``BuildingConfig``).
        """
        table_name = path.stem
        with path.open(encoding="utf-8") as fh:
            raw_data: Any = json.load(fh)

        pk = schema.primary_key if schema else "id"
        agg_specs = schema.aggregate_fields if schema else {}

        raw_rows = self._normalise(raw_data, table_name, pk)

        rows: dict[str, ConfigRow] = {}
        for raw_row in raw_rows:
            row_id = str(raw_row.get(pk, ""))
            if schema is not None:
                schema.validate_row(raw_row, row_id=row_id)
            row = ConfigRow(raw_row, table_name, agg_specs)
            rows[row_id] = row

        return ConfigTable(
            name=table_name,
            rows=rows,
            source_path=path,
            schema_name=schema.table_name if schema else None,
        )

    def load_all(self, registry: SchemaRegistry) -> dict[str, ConfigTable]:
        """Discover and load all JSON files; validate against registered schemas."""
        tables: dict[str, ConfigTable] = {}
        for path in self.discover():
            table_name = path.stem
            schema = registry.get_or_default(table_name)
            tables[table_name] = self.load_one(path, schema)
        return tables

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _normalise(
        raw_data: Any, table_name: str, pk: str
    ) -> list[dict[str, Any]]:
        """Normalise both supported JSON shapes into a flat list of row dicts."""
        if isinstance(raw_data, list):
            for item in raw_data:
                if not isinstance(item, dict):
                    raise ConfigError(
                        f"[{table_name}] Expected list of objects, "
                        f"got element of type {type(item).__name__}"
                    )
            return raw_data  # type: ignore[return-value]

        if isinstance(raw_data, dict):
            rows: list[dict[str, Any]] = []
            for key, val in raw_data.items():
                if not isinstance(val, dict):
                    raise ConfigError(
                        f"[{table_name}] dict-format row '{key}' must be an object"
                    )
                merged = {pk: key, **val}
                rows.append(merged)
            return rows

        raise ConfigError(
            f"[{table_name}] Unsupported JSON structure: expected list or dict, "
            f"got {type(raw_data).__name__}"
        )
