"""app/routes/audit.py — Immutable Cryptographic Audit Log & Verification Endpoints."""

from __future__ import annotations
from typing import Optional
from fastapi import APIRouter, Depends, Query, Request
from ..database.audit_repository import AuditRepository

router = APIRouter(prefix="/api/v1/audit", tags=["audit"])


def get_audit_repo(request: Request) -> AuditRepository:
    return request.app.state.audit_repo


@router.get("/logs")
def list_audit_logs(
    limit: int = Query(50, ge=1, le=200),
    team_id: Optional[str] = Query(None),
    audit_repo: AuditRepository = Depends(get_audit_repo)
):
    """Retrieve immutable audit ledger entries."""
    return audit_repo.list_logs(limit=limit, team_id=team_id)


@router.get("/verify")
def verify_audit_chain(audit_repo: AuditRepository = Depends(get_audit_repo)):
    """Validates the continuous SHA-256 cryptographic chain of the audit log."""
    return audit_repo.verify_chain_integrity()
