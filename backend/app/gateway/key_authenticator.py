"""app/gateway/key_authenticator.py — Bearer token authentication and team identity resolution."""

from __future__ import annotations
from typing import Any, Dict, Optional
from fastapi import HTTPException, Request, Security
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from ..database.team_repository import TeamRepository

security_bearer = HTTPBearer(auto_error=False)


def authenticate_api_key(
    request: Request,
    credentials: Optional[HTTPAuthorizationCredentials] = Security(security_bearer)
) -> Dict[str, Any]:
    """Validates the Authorization Bearer token against active API keys in the database."""
    if not credentials or not credentials.credentials:
        raise HTTPException(
            status_code=401,
            detail="Missing Authorization Bearer token. Provide an active FortressStack API key (fs_sec_...)."
        )

    raw_token = credentials.credentials
    team_repo: TeamRepository = request.app.state.team_repo
    key_info = team_repo.validate_api_key(raw_token)

    if not key_info:
        raise HTTPException(
            status_code=403,
            detail="Invalid or revoked API key. Access to sovereign AI gateway denied."
        )

    return key_info
