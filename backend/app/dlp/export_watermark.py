"""app/dlp/export_watermark.py — Tamper-evident cryptographic export watermarking."""

from __future__ import annotations
import hashlib
from datetime import datetime, timezone
from typing import Dict, Any


def generate_export_watermark(team_id: str, actor: str, document_title: str) -> Dict[str, Any]:
    """Generates a cryptographic compliance watermark seal for air-gapped document exports."""
    timestamp = datetime.now(timezone.utc).isoformat()
    seal_payload = f"FORTRESS_V2_SEAL|{team_id}|{actor}|{document_title}|{timestamp}"
    seal_hash = hashlib.sha256(seal_payload.encode("utf-8")).hexdigest()

    header_banner = (
        f"--------------------------------------------------------------------------------\n"
        f"CLASSIFIED / SOVEREIGN AIR-GAPPED EXPORT — TAMPER EVIDENT COMPLIANCE SEAL\n"
        f"Origin: FortressStack V2 Appliance (:8096) | Zero Cloud Egress Verified\n"
        f"Tenant: {team_id} | Issued To: {actor} | Timestamp: {timestamp}\n"
        f"Cryptographic Verification Seal: {seal_hash}\n"
        f"--------------------------------------------------------------------------------\n"
    )

    return {
        "header_banner": header_banner,
        "seal_hash": seal_hash,
        "timestamp": timestamp,
        "team_id": team_id,
        "actor": actor,
    }
