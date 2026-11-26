"""app/database/team_repository.py — Team, API key, and quota allocation repository."""

from __future__ import annotations
import hashlib
import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from .connection import Database


class TeamRepository:
    """Manages multi-tenant teams, API keys, and token quota deductions."""

    def __init__(self, db: Database):
        self.db = db

    def list_teams(self) -> List[Dict[str, Any]]:
        cursor = self.db.execute("SELECT * FROM teams ORDER BY created_at DESC")
        return [dict(row) for row in cursor.fetchall()]

    def get_team(self, team_id: str) -> Optional[Dict[str, Any]]:
        cursor = self.db.execute("SELECT * FROM teams WHERE id = ?", (team_id,))
        row = cursor.fetchone()
        return dict(row) if row else None

    def create_team(self, name: str, description: str = "", monthly_quota: int = 10_000_000, rate_limit_rpm: int = 120) -> Dict[str, Any]:
        team_id = f"team-{uuid.uuid4().hex[:8]}"
        now = datetime.now(timezone.utc).isoformat()
        with self.db._conn:
            self.db.execute(
                """
                INSERT INTO teams (id, name, description, monthly_token_quota, tokens_used_this_month, rate_limit_rpm, is_active, created_at, updated_at)
                VALUES (?, ?, ?, ?, 0, ?, 1, ?, ?)
                """,
                (team_id, name, description, monthly_quota, rate_limit_rpm, now, now)
            )
        return self.get_team(team_id)

    def create_api_key(self, team_id: str, label: str, role: str = "DEVELOPER", rate_limit_rpm: int = 60) -> Dict[str, Any]:
        """Generate a cryptographically secure random API key, store its SHA-256 hash, and return plaintext key once."""
        raw_token = f"fs_sec_{uuid.uuid4().hex}{uuid.uuid4().hex[:8]}"
        key_hash = hashlib.sha256(raw_token.encode("utf-8")).hexdigest()
        key_prefix = f"{raw_token[:10]}..."
        key_id = f"key-{uuid.uuid4().hex[:8]}"
        now = datetime.now(timezone.utc).isoformat()

        with self.db._conn:
            self.db.execute(
                """
                INSERT INTO api_keys (id, team_id, key_hash, key_prefix, label, role, rate_limit_rpm, is_active, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, 1, ?)
                """,
                (key_id, team_id, key_hash, key_prefix, label, role, rate_limit_rpm, now)
            )

        return {
            "id": key_id,
            "team_id": team_id,
            "raw_token": raw_token,  # Revealed only upon initial creation
            "key_prefix": key_prefix,
            "label": label,
            "role": role,
            "rate_limit_rpm": rate_limit_rpm,
            "created_at": now,
        }

    def validate_api_key(self, raw_token: str) -> Optional[Dict[str, Any]]:
        """Validate raw Bearer token by computing SHA-256 hash and looking up active key."""
        key_hash = hashlib.sha256(raw_token.encode("utf-8")).hexdigest()
        cursor = self.db.execute(
            """
            SELECT k.*, t.name as team_name, t.monthly_token_quota, t.tokens_used_this_month, t.is_active as team_active
            FROM api_keys k
            JOIN teams t ON k.team_id = t.id
            WHERE k.key_hash = ? AND k.is_active = 1 AND t.is_active = 1
            """,
            (key_hash,)
        )
        row = cursor.fetchone()
        if not row:
            return None

        # Update last used timestamp
        now = datetime.now(timezone.utc).isoformat()
        with self.db._conn:
            self.db.execute("UPDATE api_keys SET last_used_at = ? WHERE id = ?", (now, row["id"]))

        return dict(row)

    def deduct_tokens(self, team_id: str, tokens: int) -> bool:
        """Deduct tokens from team budget. Returns False if quota exceeded."""
        team = self.get_team(team_id)
        if not team:
            return False

        if team["tokens_used_this_month"] + tokens > team["monthly_token_quota"]:
            return False

        now = datetime.now(timezone.utc).isoformat()
        with self.db._conn:
            self.db.execute(
                """
                UPDATE teams
                SET tokens_used_this_month = tokens_used_this_month + ?, updated_at = ?
                WHERE id = ?
                """,
                (tokens, now, team_id)
            )
        return True
