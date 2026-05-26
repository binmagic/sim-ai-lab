from __future__ import annotations

import pytest

from backend.app.config_center.cache.runtime_cache import RuntimeCache
from backend.app.config_center.exceptions import ConfigError
from backend.app.config_center.index.index_manager import IndexManager
from backend.app.config_center.models.config_row import ConfigRow
from backend.app.config_center.models.config_table import ConfigTable
from backend.app.config_center.query.query_engine import QueryEngine
from backend.app.config_center.repository.base import BaseRepository
from backend.app.config_center.repository.registry import RepositoryRegistry
from backend.app.config_center.schema.base import BaseSchema


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

class BuildingSchema(BaseSchema):
    table_name = "BuildingConfig"
    required = ["id"]
    indexed_fields = ["group"]
    searchable_fields = ["name"]


SAMPLE = [
    {"id": "1", "name": "工厂A", "group": 1},
    {"id": "2", "name": "工厂B", "group": 2},
    {"id": "3", "name": "研究院", "group": 2},
]


def make_repo(repo_cls: type[BaseRepository] = BaseRepository) -> BaseRepository:
    rows = {r["id"]: ConfigRow(r, "BuildingConfig", {}) for r in SAMPLE}
    table = ConfigTable("BuildingConfig", rows)
    index = IndexManager(table, ["group"])
    cache = RuntimeCache()
    engine = QueryEngine(table, index, BuildingSchema, cache)
    repo = repo_cls(engine)
    return repo


# ---------------------------------------------------------------------------
# BaseRepository
# ---------------------------------------------------------------------------

class TestBaseRepository:
    def test_get(self) -> None:
        repo = make_repo()
        assert repo.get("1").get("name") == "工厂A"

    def test_get_or_none_missing(self) -> None:
        repo = make_repo()
        assert repo.get_or_none(999) is None

    def test_all(self) -> None:
        repo = make_repo()
        assert repo.count() == 3

    def test_where(self) -> None:
        repo = make_repo()
        result = repo.where(group=2)
        assert len(result) == 2

    def test_search(self) -> None:
        repo = make_repo()
        result = repo.search(name="工厂")
        assert len(result) == 2


# ---------------------------------------------------------------------------
# Custom subclass
# ---------------------------------------------------------------------------

class TestBusinessSubclass:
    def test_semantic_method(self) -> None:
        class BuildingRepository(BaseRepository):
            table_name = "BuildingConfig"

            def find_by_group(self, group: int) -> list[ConfigRow]:
                return self.where(group=group)

        repo = make_repo(BuildingRepository)
        result = repo.find_by_group(2)
        assert len(result) == 2


# ---------------------------------------------------------------------------
# RepositoryRegistry
# ---------------------------------------------------------------------------

class TestRepositoryRegistry:
    def test_register_and_get(self) -> None:
        class BuildingRepository(BaseRepository):
            table_name = "BuildingConfig"

        reg = RepositoryRegistry()
        reg.register(BuildingRepository)
        assert reg.get("BuildingConfig") is BuildingRepository

    def test_get_or_default_fallback(self) -> None:
        reg = RepositoryRegistry()
        assert reg.get_or_default("Unknown") is BaseRepository

    def test_register_empty_table_name_raises(self) -> None:
        class BadRepo(BaseRepository):
            table_name = ""

        reg = RepositoryRegistry()
        with pytest.raises(ConfigError):
            reg.register(BadRepo)
