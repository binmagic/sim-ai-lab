from __future__ import annotations

from typing import Any

from ..exceptions import IndexNotFoundError
from ..models.config_row import ConfigRow
from ..models.config_table import ConfigTable


class IndexManager:
    """Per-table index built once at load time.

    * ``primary`` – id → ConfigRow (always built)
    * ``inverted`` – declared field → value → [ConfigRow, ...]
    """

    def __init__(self, table: ConfigTable, indexed_fields: list[str]) -> None:
        self.table_name = table.name
        self.primary: dict[str, ConfigRow] = {}
        self.inverted: dict[str, dict[Any, list[ConfigRow]]] = {}

        for row in table:
            self.primary[str(row.id)] = row

        for field in indexed_fields:
            inv: dict[Any, list[ConfigRow]] = {}
            for row in table:
                val = row.get(field)
                inv.setdefault(val, []).append(row)
            self.inverted[field] = inv

    def by_id(self, key: str | int) -> ConfigRow | None:
        return self.primary.get(str(key))

    def by_field(self, field: str, value: Any) -> list[ConfigRow]:
        if field not in self.inverted:
            raise IndexNotFoundError(self.table_name, field)
        return self.inverted[field].get(value, [])

    def has_index(self, field: str) -> bool:
        return field in self.inverted
