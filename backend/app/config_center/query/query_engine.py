from __future__ import annotations

from typing import Any

from ..cache.runtime_cache import RuntimeCache
from ..exceptions import IndexNotFoundError, RowNotFoundError
from ..index.index_manager import IndexManager
from ..models.config_row import ConfigRow
from ..models.config_table import ConfigTable
from ..schema.base import BaseSchema


class QueryEngine:
    """Single-table query interface used by Repository.

    All results are drawn from IndexManager first (O(1)) and post-filtered
    for multi-condition where(). search() is always O(n) substring scan.
    """

    def __init__(
        self,
        table: ConfigTable,
        index: IndexManager,
        schema: type[BaseSchema],
        cache: RuntimeCache,
    ) -> None:
        self._table = table
        self._index = index
        self._schema = schema
        self._cache = cache

    # ------------------------------------------------------------------
    # Primary access
    # ------------------------------------------------------------------

    def get(self, key: str | int) -> ConfigRow:
        row = self._index.by_id(key)
        if row is None:
            raise RowNotFoundError(self._table.name, key)
        return row

    def get_or_none(self, key: str | int) -> ConfigRow | None:
        return self._index.by_id(key)

    # ------------------------------------------------------------------
    # Where (uses index)
    # ------------------------------------------------------------------

    def where(self, **filters: Any) -> list[ConfigRow]:
        if not filters:
            return self.all()

        cached = self._cache.get(self._table.name, "where", filters)
        if cached is not None:
            return cached

        # Validate all filters have an index before iterating
        for field in filters:
            if not self._index.has_index(field):
                raise IndexNotFoundError(self._table.name, field)

        # Start from the field with the smallest candidate set
        candidates: list[ConfigRow] | None = None
        for field, value in filters.items():
            hits = self._index.by_field(field, value)
            if candidates is None:
                candidates = list(hits)
            else:
                hit_ids = {r.id for r in hits}
                candidates = [r for r in candidates if r.id in hit_ids]

        result = candidates or []

        # Residual filter for remaining conditions (handles edge cases)
        result = [
            r for r in result
            if all(r.get(f) == v for f, v in filters.items())
        ]

        self._cache.put(self._table.name, "where", filters, result)
        return result

    # ------------------------------------------------------------------
    # Search (O(n) substring)
    # ------------------------------------------------------------------

    def search(self, **contains: Any) -> list[ConfigRow]:
        if not contains:
            return self.all()

        cached = self._cache.get(self._table.name, "search", contains)
        if cached is not None:
            return cached

        searchable = self._schema.searchable_fields or list(contains.keys())

        result = []
        for row in self._table:
            if all(
                field in searchable and str(contains[field]) in str(row.get(field, ""))
                for field in contains
            ):
                result.append(row)

        self._cache.put(self._table.name, "search", contains, result)
        return result

    # ------------------------------------------------------------------
    # Full scan
    # ------------------------------------------------------------------

    def all(self) -> list[ConfigRow]:
        return list(self._table)

    def count(self) -> int:
        return len(self._table)
