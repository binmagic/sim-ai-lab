from __future__ import annotations

from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter()


class ExperimentCreate(BaseModel):
    name: str
    version: str
    config_path: str


class ExperimentOut(BaseModel):
    id: str
    name: str
    version: str
    status: str
    created_at: str


@router.post("", response_model=ExperimentOut)
def create_experiment(body: ExperimentCreate) -> ExperimentOut:
    raise NotImplementedError


@router.get("", response_model=list[ExperimentOut])
def list_experiments() -> list[ExperimentOut]:
    raise NotImplementedError


@router.get("/{experiment_id}", response_model=ExperimentOut)
def get_experiment(experiment_id: str) -> ExperimentOut:
    raise NotImplementedError


@router.delete("/{experiment_id}")
def delete_experiment(experiment_id: str) -> dict:
    raise NotImplementedError
