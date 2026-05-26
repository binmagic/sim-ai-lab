from __future__ import annotations

from ..exceptions import ConfigError
from .base import BaseRepository


class RepositoryRegistry:
    """Optional registry that maps table names to custom Repository subclasses.

    When ConfigManager builds repositories, it checks here first.
    Tables without a registered class get a plain BaseRepository.
    """

    def __init__(self) -> None:
        self._registry: dict[str, type[BaseRepository]] = {}

    def register(self, repo_cls: type[BaseRepository]) -> None:
        name = repo_cls.table_name
        if not name:
            raise ConfigError(
                f"Cannot register {repo_cls.__name__}: table_name is empty"
            )
        self._registry[name] = repo_cls

    def get(self, table_name: str) -> type[BaseRepository] | None:
        return self._registry.get(table_name)

    def get_or_default(self, table_name: str) -> type[BaseRepository]:
        return self._registry.get(table_name, BaseRepository)
