from __future__ import annotations

from collections import OrderedDict
from typing import Any

from ..models.config_row import ConfigRow

_MAXSIZE = 1024


class RuntimeCache:
    """LRU cache for where() and search() results, keyed by (table, op, kwargs).

    Not thread-safe; MVP is single-threaded during simulation.
    """

    def __init__(self, maxsize: int = _MAXSIZE) -> None:
        self._maxsize = maxsize
        self._store: OrderedDict[tuple, list[ConfigRow]] = OrderedDict()

    def _make_key(self, table_name: str, op: str, kwargs: dict[str, Any]) -> tuple:
        return (table_name, op, tuple(sorted(kwargs.items())))

    def get(self, table_name: str, op: str, kwargs: dict[str, Any]) -> list[ConfigRow] | None:
        key = self._make_key(table_name, op, kwargs)
        if key in self._store:
            self._store.move_to_end(key)
            return self._store[key]
        return None

    def put(self, table_name: str, op: str, kwargs: dict[str, Any], value: list[ConfigRow]) -> None:
        key = self._make_key(table_name, op, kwargs)
        self._store[key] = value
        self._store.move_to_end(key)
        while len(self._store) > self._maxsize:
            self._store.popitem(last=False)

    def invalidate(self, table_name: str | None = None) -> None:
        if table_name is None:
            self._store.clear()
        else:
            to_delete = [k for k in self._store if k[0] == table_name]
            for k in to_delete:
                del self._store[k]
