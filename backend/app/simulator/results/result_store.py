from __future__ import annotations

import json
from pathlib import Path
from typing import Literal

from app.simulator.collectors.daily_snapshot import DailySnapshot


_OUTPUT_DIR = Path("data/sim_results")


class ResultStore:
    """Persists simulation snapshots to Parquet (preferred) or JSONL (fallback).

    Files land in data/sim_results/<run_id>.parquet + <run_id>.meta.json.
    """

    def save(
        self,
        snapshots: list[DailySnapshot],
        run_id: str,
        fmt: Literal["parquet", "jsonl"] = "parquet",
    ) -> tuple[Path, Path]:
        """Write snapshots and return (result_path, meta_path)."""
        _OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        meta_path = _OUTPUT_DIR / f"{run_id}.meta.json"
        records = [s.model_dump() for s in snapshots]

        if fmt == "parquet":
            result_path = self._write_parquet(run_id, records)
        else:
            result_path = self._write_jsonl(run_id, records)

        meta_path.write_text(
            json.dumps(
                {
                    "run_id": run_id,
                    "fmt": fmt,
                    "result_path": str(result_path),
                    "snapshot_count": len(snapshots),
                },
                indent=2,
            )
        )
        return result_path, meta_path

    def _write_parquet(self, run_id: str, records: list[dict]) -> Path:
        try:
            import pandas as pd

            path = _OUTPUT_DIR / f"{run_id}.parquet"
            pd.DataFrame(records).to_parquet(path, index=False)
            return path
        except (ImportError, Exception):
            # Fallback to jsonl if pyarrow or pandas unavailable
            return self._write_jsonl(run_id, records)

    def _write_jsonl(self, run_id: str, records: list[dict]) -> Path:
        path = _OUTPUT_DIR / f"{run_id}.jsonl"
        with path.open("w", encoding="utf-8") as f:
            for r in records:
                f.write(json.dumps(r) + "\n")
        return path

    @staticmethod
    def load(result_path: str | Path) -> "list[dict]":
        """Load snapshot records from parquet or jsonl."""
        path = Path(result_path)
        if path.suffix == ".parquet":
            import pandas as pd

            return pd.read_parquet(path).to_dict(orient="records")
        # jsonl
        records = []
        with path.open(encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    records.append(json.loads(line))
        return records
