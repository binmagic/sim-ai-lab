from __future__ import annotations

from pydantic import BaseModel

from app.analysis.service import CombinedReport


class AnalysisRunRequest(BaseModel):
    run_id: str
    result_path: str


class AnalysisRunResponse(CombinedReport):
    pass
