from __future__ import annotations

from ..exceptions import TableNotFoundError
from ..models.config_table import ConfigTable


class TableStore:
    """In-memory container for all loaded ConfigTable instances."""

    def __init__(self) -> None:
        self.tables: dict[str, ConfigTable] = {}

    def put(self, table: ConfigTable) -> None:
        self.tables[table.name] = table

    def get(self, name: str) -> ConfigTable:
        try:
            return self.tables[name]
        except KeyError:
            raise TableNotFoundError(name)

    def has(self, name: str) -> bool:
        return name in self.tables

    def names(self) -> list[str]:
        return list(self.tables)

    def clear(self) -> None:
        self.tables.clear()
