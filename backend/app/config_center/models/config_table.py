from __future__ import annotations

from pathlib import Path
from typing import Iterator

from .config_row import ConfigRow


class ConfigTable:
    """In-memory table holding all rows for one config file.

    ``rows`` is keyed by the string form of the primary key.
    """

    __slots__ = ("name", "rows", "source_path", "schema_name")

    def __init__(
        self,
        name: str,
        rows: dict[str, ConfigRow],
        *,
        source_path: Path | None = None,
        schema_name: str | None = None,
    ) -> None:
        self.name = name
        self.rows = rows
        self.source_path = source_path
        self.schema_name = schema_name

    # ------------------------------------------------------------------
    # Iteration & inspection
    # ------------------------------------------------------------------

    def __iter__(self) -> Iterator[ConfigRow]:
        return iter(self.rows.values())

    def __len__(self) -> int:
        return len(self.rows)

    def __repr__(self) -> str:
        return f"<ConfigTable '{self.name}' rows={len(self.rows)}>"

    # ------------------------------------------------------------------
    # Row access
    # ------------------------------------------------------------------

    def get_row(self, key: str | int) -> ConfigRow | None:
        return self.rows.get(str(key))
