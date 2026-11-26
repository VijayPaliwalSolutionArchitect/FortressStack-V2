"""app/routes/models.py — Local Model Registry & Hardware Telemetry Endpoints."""

from __future__ import annotations
from fastapi import APIRouter, Depends, Request
from ..database.model_repository import ModelRepository

router = APIRouter(prefix="/api/v1/models", tags=["models"])


def get_model_repo(request: Request) -> ModelRepository:
    return request.app.state.model_repo


@router.get("")
def list_models(model_repo: ModelRepository = Depends(get_model_repo)):
    """Returns local model weights inventory, quantization, and VRAM utilization."""
    return model_repo.list_models()


@router.get("/hardware")
def get_hardware_telemetry(model_repo: ModelRepository = Depends(get_model_repo)):
    """Returns on-prem GPU/CPU hardware sensors, memory utilization, and airgap status."""
    return model_repo.get_hardware_telemetry()
