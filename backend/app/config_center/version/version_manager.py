from __future__ import annotations

import json
from pathlib import Path

from ..exceptions import ConfigError, SnapshotError

_INDEX_FILE = "_versions.json"


class VersionManager:
    """Persistent index mapping experiment_id → snapshot directory path.

    MVP scope: path routing only.  No version number semantics, no
    parent-child inheritance, no diff views.  Stored as a JSON file at
    data/snapshots/_versions.json so it survives process restarts.
    """

    def __init__(self, snapshots_root: Path) -> None:
        self.index_file = snapshots_root / _INDEX_FILE
        self._index: dict[str, str] = self._load()

    def _load(self) -> dict[str, str]:
        if self.index_file.exists():
            return json.loads(self.index_file.read_text(encoding="utf-8"))
        return {}

    def _save(self) -> None:
        self.index_file.parent.mkdir(parents=True, exist_ok=True)
        self.index_file.write_text(
            json.dumps(self._index, indent=2, ensure_ascii=False)
        )

    def register(self, experiment_id: str, snapshot_dir: Path) -> None:
        """Register a snapshot directory for an experiment.

        Raises ConfigError if experiment_id is already registered to prevent
        accidental overwrite of historical snapshots.
        """
        if experiment_id in self._index:
            raise ConfigError(
                f"experiment_id '{experiment_id}' is already registered "
                f"(snapshot: {self._index[experiment_id]}). "
                f"Use a different id or delete the existing snapshot first."
            )
        self._index[experiment_id] = str(snapshot_dir)
        self._save()

    def resolve(self, experiment_id: str) -> Path:
        if experiment_id not in self._index:
            raise SnapshotError(
                f"No snapshot registered for experiment '{experiment_id}'"
            )
        return Path(self._index[experiment_id])

    def all(self) -> dict[str, Path]:
        return {k: Path(v) for k, v in self._index.items()}
