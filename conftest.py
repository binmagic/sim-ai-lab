from __future__ import annotations

import sys
from pathlib import Path

# Make `app` importable from repo root — tests live at tests/ but code is in backend/
sys.path.insert(0, str(Path(__file__).parent / "backend"))
