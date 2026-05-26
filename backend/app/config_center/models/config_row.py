from __future__ import annotations

import re
from typing import Any

_SUFFIX_RE = re.compile(r"^(?P<stem>.+?)(?P<idx>\d+)$")


class ConfigRow:
    """Immutable single row from a config table.

    Dynamic field aggregation: when the schema declares
      ``aggregate_fields = {"properties": "property"}``
    accessing ``row.properties`` returns a list built by collecting
    ``property1, property2, ...`` in ascending numeric order, skipping
    empty/None/zero values.

    Raw field access (``row.property1``, ``row["property1"]``) still works.
    """

    __slots__ = ("_raw", "_table_name", "_agg_specs", "_agg_cache")

    def __init__(
        self,
        raw: dict[str, Any],
        table_name: str,
        aggregate_specs: dict[str, str],
    ) -> None:
        object.__setattr__(self, "_raw", raw)
        object.__setattr__(self, "_table_name", table_name)
        object.__setattr__(self, "_agg_specs", aggregate_specs)
        object.__setattr__(self, "_agg_cache", {})

    # ------------------------------------------------------------------
    # Core access
    # ------------------------------------------------------------------

    def __getattr__(self, name: str) -> Any:
        raw: dict[str, Any] = object.__getattribute__(self, "_raw")
        # 1. Direct field in raw data
        if name in raw:
            return raw[name]
        # 2. Declared aggregate field
        agg_specs: dict[str, str] = object.__getattribute__(self, "_agg_specs")
        if name in agg_specs:
            cache: dict[str, list] = object.__getattribute__(self, "_agg_cache")
            if name not in cache:
                cache[name] = self._build_aggregate(raw, agg_specs[name])
            return cache[name]
        raise AttributeError(
            f"ConfigRow (table='{self._table_name}') has no field '{name}'"
        )

    def __getitem__(self, key: str) -> Any:
        raw: dict[str, Any] = object.__getattribute__(self, "_raw")
        if key in raw:
            return raw[key]
        raise KeyError(f"'{key}' not in row (table='{self._table_name}')")

    def get(self, key: str, default: Any = None) -> Any:
        raw: dict[str, Any] = object.__getattribute__(self, "_raw")
        return raw.get(key, default)

    def __setattr__(self, name: str, value: Any) -> None:
        raise AttributeError("ConfigRow is immutable")

    def __repr__(self) -> str:
        pk = object.__getattribute__(self, "_raw").get("id", "?")
        return f"<ConfigRow table='{self._table_name}' id='{pk}'>"

    # ------------------------------------------------------------------
    # Convenience properties
    # ------------------------------------------------------------------

    @property
    def id(self) -> Any:
        return object.__getattribute__(self, "_raw").get("id")

    @property
    def table_name(self) -> str:
        return object.__getattribute__(self, "_table_name")

    # ------------------------------------------------------------------
    # Serialization
    # ------------------------------------------------------------------

    def to_dict(self) -> dict[str, Any]:
        """Return raw data merged with pre-computed aggregates."""
        raw: dict[str, Any] = object.__getattribute__(self, "_raw")
        agg_specs: dict[str, str] = object.__getattribute__(self, "_agg_specs")
        result = dict(raw)
        for agg_name, stem in agg_specs.items():
            result[agg_name] = self._build_aggregate(raw, stem)
        return result

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _build_aggregate(raw: dict[str, Any], stem: str) -> list[Any]:
        """Collect stem+N keys in ascending numeric order, skipping empties."""
        candidates: list[tuple[int, Any]] = []
        for key, val in raw.items():
            m = _SUFFIX_RE.match(key)
            if m and m.group("stem") == stem:
                if val not in (None, "", 0, [], {}):
                    candidates.append((int(m.group("idx")), val))
        candidates.sort(key=lambda t: t[0])
        return [v for _, v in candidates]
