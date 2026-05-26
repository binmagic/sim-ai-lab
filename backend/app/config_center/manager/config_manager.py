from __future__ import annotations

import re
from pathlib import Path
from typing import TYPE_CHECKING

from ..cache.runtime_cache import RuntimeCache
from ..exceptions import ConfigError, TableNotFoundError
from ..index.index_manager import IndexManager
from ..loader.json_loader import JsonLoader
from ..query.query_engine import QueryEngine
from ..repository.base import BaseRepository
from ..repository.registry import RepositoryRegistry
from ..schema.registry import SchemaRegistry
from ..snapshot.snapshot_manager import SnapshotManager
from ..store.table_store import TableStore
from ..version.version_manager import VersionManager

# Attribute name derived from table name: "BuildingConfig" → "building"
_CONFIG_SUFFIX_RE = re.compile(r"Config$", re.IGNORECASE)


def _table_to_attr(table_name: str) -> str:
    """Convert "BuildingConfig" → "building", "HeroConfig" → "hero"."""
    name = _CONFIG_SUFFIX_RE.sub("", table_name)
    # CamelCase → snake_case
    s = re.sub(r"([A-Z])", lambda m: "_" + m.group(1).lower(), name).lstrip("_")
    return s


class ConfigManager:
    """Facade and single entry-point for the entire Config Center.

    Typical usage::

        manager = ConfigManager(Path("data"))
        manager.load_all()

        building = manager.building.get(15)
        industrial = manager.building.where(group=2)
        hits = manager.building.search(name="无人机")

        # Snapshot current tables before starting experiment
        manager.snapshot("exp_001")

        # Replay experiment deterministically
        replay = manager.for_experiment("exp_001")
        replay.load_all()
        row = replay.building.get(15)
    """

    def __init__(
        self,
        data_root: Path,
        *,
        schema_registry: SchemaRegistry | None = None,
        repo_registry: RepositoryRegistry | None = None,
    ) -> None:
        self._data_root = data_root
        self._tables_root = data_root / "config_tables"
        self._snapshots_root = data_root / "snapshots"

        self._schema_registry = schema_registry or SchemaRegistry()
        self._repo_registry = repo_registry or RepositoryRegistry()

        self._store = TableStore()
        self._indexes: dict[str, IndexManager] = {}
        self._engines: dict[str, QueryEngine] = {}
        self._cache = RuntimeCache()
        self._repositories: dict[str, BaseRepository] = {}

        self._snapshot_manager = SnapshotManager(self._snapshots_root)
        self._version_manager = VersionManager(self._snapshots_root)

        self._loaded = False

    # ------------------------------------------------------------------
    # Loading
    # ------------------------------------------------------------------

    def load_all(self) -> None:
        """Scan tables_root, validate, index, and wire repositories."""
        loader = JsonLoader(self._tables_root)
        tables = loader.load_all(self._schema_registry)

        self._store.clear()
        self._indexes.clear()
        self._engines.clear()
        self._cache.invalidate()
        self._repositories.clear()

        for name, table in tables.items():
            self._store.put(table)
            schema_cls = self._schema_registry.get_or_default(name)
            idx = IndexManager(table, schema_cls.indexed_fields)
            engine = QueryEngine(table, idx, schema_cls, self._cache)
            repo_cls = self._repo_registry.get_or_default(name)
            repo = repo_cls(engine)
            self._indexes[name] = idx
            self._engines[name] = engine
            self._repositories[name] = repo

        self._loaded = True

    def reload(self, table_name: str | None = None) -> None:
        """Hot-reload one or all tables from disk (development only)."""
        if table_name is None:
            self.load_all()
            return
        loader = JsonLoader(self._tables_root)
        schema_cls = self._schema_registry.get_or_default(table_name)
        path = self._tables_root / f"{table_name}.json"
        if not path.exists():
            raise ConfigError(f"Table file not found: {path}")
        table = loader.load_one(path, schema_cls)
        self._store.put(table)
        idx = IndexManager(table, schema_cls.indexed_fields)
        engine = QueryEngine(table, idx, schema_cls, self._cache)
        repo_cls = self._repo_registry.get_or_default(table_name)
        self._indexes[table_name] = idx
        self._engines[table_name] = engine
        self._repositories[table_name] = repo_cls(engine)
        self._cache.invalidate(table_name)

    # ------------------------------------------------------------------
    # Snapshot / Version
    # ------------------------------------------------------------------

    def snapshot(self, experiment_id: str) -> Path:
        """Save current table files as a snapshot and register it."""
        snap_dir = self._snapshot_manager.create(experiment_id, self._tables_root)
        self._version_manager.register(experiment_id, snap_dir)
        return snap_dir

    def for_experiment(self, experiment_id: str) -> "ConfigManager":
        """Return a new ConfigManager backed by the snapshot for experiment_id."""
        snap_dir = self._version_manager.resolve(experiment_id)
        # Snapshot dir acts as "data/config_tables" for the replay instance;
        # we point its tables_root directly at the snapshot directory.
        replay = _SnapshotConfigManager(
            data_root=self._data_root,
            tables_root=snap_dir,
            schema_registry=self._schema_registry,
            repo_registry=self._repo_registry,
            snapshots_root=self._snapshots_root,
        )
        return replay

    # ------------------------------------------------------------------
    # Dynamic attribute → Repository
    # ------------------------------------------------------------------

    def __getattr__(self, name: str) -> BaseRepository:
        # Avoid infinite recursion on internal attrs
        if name.startswith("_"):
            raise AttributeError(name)
        # Try reverse-lookup: attr name "building" → "BuildingConfig"
        for table_name, repo in self._repositories.items():
            if _table_to_attr(table_name) == name:
                return repo
        raise AttributeError(
            f"No repository found for attribute '{name}'. "
            f"Available: {[_table_to_attr(t) for t in self._repositories]}"
        )

    def table_names(self) -> list[str]:
        return self._store.names()


class _SnapshotConfigManager(ConfigManager):
    """Internal variant whose tables_root points at a snapshot directory."""

    def __init__(
        self,
        data_root: Path,
        tables_root: Path,
        schema_registry: SchemaRegistry,
        repo_registry: RepositoryRegistry,
        snapshots_root: Path,
    ) -> None:
        super().__init__(
            data_root,
            schema_registry=schema_registry,
            repo_registry=repo_registry,
        )
        self._tables_root = tables_root
        self._snapshots_root = snapshots_root


# ------------------------------------------------------------------
# Process-level singleton
# ------------------------------------------------------------------

_instance: ConfigManager | None = None


def get_config() -> ConfigManager:
    """Return the process-level ConfigManager singleton.

    Call ``get_config().load_all()`` once at application startup.
    """
    global _instance
    if _instance is None:
        from pathlib import Path as _Path
        _instance = ConfigManager(_Path("data"))
    return _instance
