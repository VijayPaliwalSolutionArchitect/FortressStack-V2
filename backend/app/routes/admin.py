"""app/routes/admin.py — Sovereign Appliance Telemetry, Egress Verification, and Fleet Stats."""

from __future__ import annotations
from fastapi import APIRouter, Depends, Request
from ..config import settings
from ..database.team_repository import TeamRepository
from ..database.model_repository import ModelRepository
from ..database.audit_repository import AuditRepository

router = APIRouter(prefix="/api/v1/admin", tags=["admin"])


def get_team_repo(request: Request) -> TeamRepository:
    return request.app.state.team_repo


def get_model_repo(request: Request) -> ModelRepository:
    return request.app.state.model_repo


def get_audit_repo(request: Request) -> AuditRepository:
    return request.app.state.audit_repo


@router.get("/stats")
def get_appliance_stats(
    team_repo: TeamRepository = Depends(get_team_repo),
    model_repo: ModelRepository = Depends(get_model_repo),
    audit_repo: AuditRepository = Depends(get_audit_repo)
):
    teams = team_repo.list_teams()
    models = model_repo.list_models()
    hardware = model_repo.get_hardware_telemetry()
    chain_status = audit_repo.verify_chain_integrity()

    total_tokens_used = sum(t["tokens_used_this_month"] for t in teams)

    return {
        "appliance": "FortressStack V2",
        "version": settings.app_version,
        "airgap_mode": settings.airgap_mode,
        "external_egress_allowed": settings.allow_external_egress,
        "active_teams_count": len(teams),
        "total_tokens_consumed_month": total_tokens_used,
        "local_models_ready": len([m for m in models if m["status"] == "READY"]),
        "vram_utilization_percent": hardware["vram_utilization_percent"],
        "cryptographic_audit_verified": chain_status["verified"],
        "ports": {
            "backend": settings.app_port,
            "frontend": settings.frontend_port,
            "ollama_runtime": 11434,
        }
    }
