from __future__ import annotations

from fastapi import APIRouter

router = APIRouter()


@router.get("")
def list_reports() -> list[dict]:
    raise NotImplementedError


@router.get("/{report_id}")
def get_report(report_id: str) -> dict:
    raise NotImplementedError
