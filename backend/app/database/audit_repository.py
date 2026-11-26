"""app/database/audit_repository.py — Cryptographic Append-Only Audit Trail with SHA-256 Chaining."""

from __future__ import annotations
import hashlib
import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from .connection import Database


class AuditRepository:
    """Maintains an immutable audit ledger where each record is cryptographically linked to the previous record."""

    GENESIS_HASH = "0000000000000000000000000000000000000000000000000000000000000000"

    def __init__(self, db: Database):
        self.db = db

    def get_latest_hash(self) -> str:
        cursor = self.db.execute("SELECT row_hash FROM audit_logs ORDER BY timestamp DESC LIMIT 1")
        row = cursor.fetchone()
        return row["row_hash"] if row else self.GENESIS_HASH

    def log_event(
        self,
        actor: str,
        action: str,
        team_id: Optional[str] = None,
        resource_id: Optional[str] = None,
        status: str = "ALLOWED",
        egress_destination: Optional[str] = None,
        dlp_violations: Optional[str] = "none",
    ) -> str:
        """Append an auditable event chained with the SHA-256 hash of the preceding entry."""
        log_id = f"aud-{uuid.uuid4().hex[:8]}"
        timestamp = datetime.now(timezone.utc).isoformat()
        prev_hash = self.get_latest_hash()

        # Compute cryptographic hash: SHA256(prev_hash + timestamp + actor + action + status)
        payload = f"{prev_hash}|{timestamp}|{actor}|{action}|{status}|{egress_destination or ''}|{dlp_violations or ''}"
        row_hash = hashlib.sha256(payload.encode("utf-8")).hexdigest()

        with self.db._conn:
            self.db.execute(
                """
                INSERT INTO audit_logs (id, timestamp, team_id, actor, action, resource_id, status, egress_destination, dlp_violations_detected, prev_hash, row_hash)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (log_id, timestamp, team_id, actor, action, resource_id, status, egress_destination, dlp_violations, prev_hash, row_hash)
            )

        return log_id

    def list_logs(self, limit: int = 50, team_id: Optional[str] = None) -> List[Dict[str, Any]]:
        if team_id:
            cursor = self.db.execute("SELECT * FROM audit_logs WHERE team_id = ? ORDER BY timestamp DESC LIMIT ?", (team_id, limit))
        else:
            cursor = self.db.execute("SELECT * FROM audit_logs ORDER BY timestamp DESC LIMIT ?", (limit,))
        return [dict(row) for row in cursor.fetchall()]

    def verify_chain_integrity(self) -> Dict[str, Any]:
        """Verify cryptographic chain continuity from genesis to latest record."""
        cursor = self.db.execute("SELECT * FROM audit_logs ORDER BY timestamp ASC")
        rows = cursor.fetchall()
        if not rows:
            return {"verified": True, "total_records": 0, "status": "EMPTY_GENESIS"}

        expected_prev_hash = self.GENESIS_HASH
        for idx, row in enumerate(rows):
            if row["prev_hash"] != expected_prev_hash:
                return {
                    "verified": False,
                    "failed_at_index": idx,
                    "failed_record_id": row["id"],
                    "error": "Prev hash mismatch — possible tampering detected",
                }
            payload = f"{row['prev_hash']}|{row['timestamp']}|{row['actor']}|{row['action']}|{row['status']}|{row['egress_destination'] or ''}|{row['dlp_violations_detected'] or ''}"
            computed_hash = hashlib.sha256(payload.encode("utf-8")).hexdigest()
            if computed_hash != row["row_hash"]:
                return {
                    "verified": False,
                    "failed_at_index": idx,
                    "failed_record_id": row["id"],
                    "error": "Row hash corruption",
                }
            expected_prev_hash = row["row_hash"]

        return {
            "verified": True,
            "total_records": len(rows),
            "latest_hash": expected_prev_hash,
            "status": "CHAIN_INTACT_VERIFIED",
        }
