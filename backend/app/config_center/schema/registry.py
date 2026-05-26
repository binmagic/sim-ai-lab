from __future__ import annotations

from ..exceptions import ConfigError
from .base import BaseSchema, _DefaultSchema


class SchemaRegistry:
    """Maps table names to their schema classes."""

    def __init__(self) -> None:
        self._registry: dict[str, type[BaseSchema]] = {}

    def register(self, schema_cls: type[BaseSchema]) -> None:
        name = schema_cls.table_name
        if not name:
            raise ConfigError(
                f"Cannot register {schema_cls.__name__}: table_name is empty"
            )
        if name in self._registry:
            raise ConfigError(
                f"Schema for table '{name}' is already registered "
                f"({self._registry[name].__name__})"
            )
        self._registry[name] = schema_cls

    def get(self, table_name: str) -> type[BaseSchema] | None:
        return self._registry.get(table_name)

    def get_or_default(self, table_name: str) -> type[BaseSchema]:
        schema = self._registry.get(table_name)
        if schema is None:
            # Dynamically produce a _DefaultSchema with the correct table_name
            # so error messages still reference the right table.
            return type(
                "_DefaultSchema",
                (_DefaultSchema,),
                {"table_name": table_name},
            )
        return schema

    def all_names(self) -> list[str]:
        return list(self._registry)
