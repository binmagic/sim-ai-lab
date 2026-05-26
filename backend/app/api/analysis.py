from __future__ import annotations

from fastapi import APIRouter, HTTPException

from app.analysis.service import AnalysisService
from app.schemas.analysis import AnalysisRunRequest, AnalysisRunResponse

router = APIRouter()

_service = AnalysisService()


@router.post("/run", response_model=AnalysisRunResponse)
def run_analysis(body: AnalysisRunRequest) -> AnalysisRunResponse:
    try:
        report = _service.run(body.run_id, body.result_path)
        return AnalysisRunResponse(**report.model_dump())
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=f"Result file not found: {exc}") from exc
