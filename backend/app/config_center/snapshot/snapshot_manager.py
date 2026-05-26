from __future__ import annotations

import json
import shutil
from datetime import datetime, timezone
from pathlib import Path

from ..exceptions import SnapshotError


class SnapshotManager:
    """Copies live JSON table files to data/snapshots/<experiment_id>/.

    Snapshot = raw JSON originals (not ConfigTable serialisation) so that
    replaying an experiment uses the exact same JsonLoader path, with no
    risk of format drift.
    """

    def __init__(self, snapshots_root: Path) -> None:
        self.snapshots_root = snapshots_root

    def create(self, experiment_id: str, source_root: Path) -> Path:
        """Copy all *.json from source_root to a new snapshot directory."""
        if not source_root.exists():
            raise SnapshotError(
                f"Source directory does not exist: {source_root}"
            )
        snap_dir = self.snapshots_root / experiment_id
        if snap_dir.exists():
            raise SnapshotError(
                f"Snapshot '{experiment_id}' already exists at {snap_dir}"
            )
        snap_dir.mkdir(parents=True)

        table_files: list[str] = []
        for src in sorted(source_root.glob("*.json")):
            shutil.copy2(src, snap_dir / src.name)
            table_files.append(src.name)

        manifest = {
            "experiment_id": experiment_id,
            "created_at": datetime.now(tz=timezone.utc).isoformat(),
            "source_root": str(source_root),
            "table_files": table_files,
            "schema_versions": {},
        }
        (snap_dir / "manifest.json").write_text(
            json.dumps(manifest, indent=2, ensure_ascii=False)
        )
        return snap_dir

    def load(self, experiment_id: str) -> Path:
        """Return the snapshot directory path for use with JsonLoader."""
        snap_dir = self.snapshots_root / experiment_id
        if not snap_dir.exists():
            raise SnapshotError(
                f"Snapshot '{experiment_id}' not found at {snap_dir}"
            )
        return snap_dir

    def exists(self, experiment_id: str) -> bool:
        return (self.snapshots_root / experiment_id).exists()

    def list(self) -> list[str]:
        if not self.snapshots_root.exists():
            return []
        return [
            p.name
            for p in self.snapshots_root.iterdir()
            if p.is_dir() and p.name != "_versions.json"
        ]
