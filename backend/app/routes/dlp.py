"""app/routes/dlp.py — Data Loss Prevention, Classification & Watermarking Endpoints."""

from __future__ import annotations
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from ..dlp.classification_scanner import ClassificationScanner
from ..dlp.pii_sanitizer import PIISanitizer
from ..dlp.export_watermark import generate_export_watermark

router = APIRouter(prefix="/api/v1/dlp", tags=["dlp"])


class ScanRequest(BaseModel):
    text: str = Field(..., min_length=1)


class WatermarkRequest(BaseModel):
    team_id: str
    actor: str = "security-officer@defense.internal"
    document_title: str


@router.post("/scan")
def scan_dlp_policy(req: ScanRequest):
    classification = ClassificationScanner.scan(req.text)
    sanitized_text, redacted_items = PIISanitizer.sanitize(req.text)

    return {
        "classification": classification,
        "redacted_items": redacted_items,
        "sanitized_text": sanitized_text,
        "airgap_safe": True,
    }


@router.post("/export-watermark")
def create_export_watermark(req: WatermarkRequest):
    return generate_export_watermark(
        team_id=req.team_id,
        actor=req.actor,
        document_title=req.document_title,
    )
