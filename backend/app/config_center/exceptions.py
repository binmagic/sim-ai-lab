from __future__ import annotations


class ConfigError(Exception):
    """Base exception for all config_center errors."""


class SchemaValidationError(ConfigError):
    """A table row is missing a required field declared in its schema."""

    def __init__(self, table: str, row_id: str | None, missing: list[str]) -> None:
        self.table = table
        self.row_id = row_id
        self.missing = missing
        fields = ", ".join(missing)
        loc = f"row '{row_id}'" if row_id else "unknown row"
        super().__init__(f"[{table}] {loc} missing required fields: {fields}")


class TableNotFoundError(ConfigError):
    """Requested table is not loaded in TableStore."""

    def __init__(self, name: str) -> None:
        super().__init__(f"Table '{name}' not found in store. Did you call load_all()?")


class RowNotFoundError(ConfigError):
    """Requested row id does not exist in the table."""

    def __init__(self, table: str, key: str | int) -> None:
        super().__init__(f"[{table}] row '{key}' not found")


class IndexNotFoundError(ConfigError):
    """where() called on a field that has no declared index."""

    def __init__(self, table: str, field: str) -> None:
        super().__init__(
            f"[{table}] no index for '{field}'. "
            f"Declare it in your schema's indexed_fields to enable where('{field}=...')"
        )


class SnapshotError(ConfigError):
    """Errors related to snapshot creation or loading."""
