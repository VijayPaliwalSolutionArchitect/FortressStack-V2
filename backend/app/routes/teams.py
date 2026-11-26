"""app/routes/teams.py — Multi-tenant team and API key management endpoints."""

from __future__ import annotations
from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, Field

from ..database.team_repository import TeamRepository

router = APIRouter(prefix="/api/v1/teams", tags=["teams"])


class CreateTeamRequest(BaseModel):
    name: str = Field(..., min_length=2)
    description: Optional[str] = ""
    monthly_quota: Optional[int] = 10_000_000
    rate_limit_rpm: Optional[int] = 120


class CreateKeyRequest(BaseModel):
    label: str = Field(..., min_length=2)
    role: Optional[str] = "DEVELOPER"
    rate_limit_rpm: Optional[int] = 60


def get_team_repo(request: Request) -> TeamRepository:
    return request.app.state.team_repo


@router.get("")
def list_teams(team_repo: TeamRepository = Depends(get_team_repo)):
    return team_repo.list_teams()


@router.post("")
def create_team(req: CreateTeamRequest, team_repo: TeamRepository = Depends(get_team_repo)):
    team = team_repo.create_team(
        name=req.name,
        description=req.description or "",
        monthly_quota=req.monthly_quota or 10_000_000,
        rate_limit_rpm=req.rate_limit_rpm or 120,
    )
    return team


@router.get("/{team_id}")
def get_team(team_id: str, team_repo: TeamRepository = Depends(get_team_repo)):
    team = team_repo.get_team(team_id)
    if not team:
        raise HTTPException(status_code=404, detail="Team not found")
    return team


@router.post("/{team_id}/keys")
def create_api_key(
    team_id: str,
    req: CreateKeyRequest,
    team_repo: TeamRepository = Depends(get_team_repo)
):
    team = team_repo.get_team(team_id)
    if not team:
        raise HTTPException(status_code=404, detail="Team not found")
    return team_repo.create_api_key(
        team_id=team_id,
        label=req.label,
        role=req.role or "DEVELOPER",
        rate_limit_rpm=req.rate_limit_rpm or 60,
    )
