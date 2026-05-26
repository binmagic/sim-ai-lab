from __future__ import annotations

from typing import Any, ClassVar

from ..models.config_row import ConfigRow
from ..query.query_engine import QueryEngine


class BaseRepository:
    """Thin wrapper around QueryEngine providing a stable public API.

    Business subclasses add semantic methods::

        class BuildingRepository(BaseRepository):
            table_name = "BuildingConfig"

            def find_by_group(self, group: int) -> list[ConfigRow]:
                return self.where(group=group)
    """

    table_name: ClassVar[str] = ""

    def __init__(self, query: QueryEngine) -> None:
        self._query = query

    def get(self, key: str | int) -> ConfigRow:
        return self._query.get(key)

    def get_or_none(self, key: str | int) -> ConfigRow | None:
        return self._query.get_or_none(key)

    def all(self) -> list[ConfigRow]:
        return self._query.all()

    def where(self, **filters: Any) -> list[ConfigRow]:
        return self._query.where(**filters)

    def search(self, **contains: Any) -> list[ConfigRow]:
        return self._query.search(**contains)

    def count(self) -> int:
        return self._query.count()
