"""backend/tests/test_dlp_and_classification.py — DLP classification and PII sanitization tests."""

from app.dlp.classification_scanner import ClassificationScanner
from app.dlp.pii_sanitizer import PIISanitizer
from app.dlp.export_watermark import generate_export_watermark


def test_classification_scanner_detects_top_secret():
    res = ClassificationScanner.scan("This document contains TOP SECRET // NOFORN tactical payload telemetry.")
    assert res["classification_level"] == "TOP_SECRET"
    assert res["is_classified"] is True
    assert res["requires_airgap_isolation"] is True


def test_classification_scanner_detects_itar_secret():
    res = ClassificationScanner.scan("Contains ITAR RESTRICTED defense guidance avionics schematics.")
    assert res["classification_level"] == "SECRET"
    assert res["is_classified"] is True


def test_classification_scanner_unclassified():
    res = ClassificationScanner.scan("Quarterly office pantry coffee beans order list.")
    assert res["classification_level"] == "UNCLASSIFIED"
    assert res["is_classified"] is False


def test_pii_sanitizer_masks_ssn_and_aadhaar():
    text = "Officer SSN is 000-12-3456 and contractor Aadhaar is 1234 5678 9012."
    clean, types = PIISanitizer.sanitize(text)
    assert "[REDACTED_SSN]" in clean
    assert "[REDACTED_AADHAAR]" in clean
    assert "000-12-3456" not in clean


def test_pii_sanitizer_masks_aws_key_and_github_pat():
    text = "Key AKIAIOSFODNN7EXAMPLE used with token ghp_11BXLBC5Q0pkw8JKasYKKV_ZuXiLH3GdRhHo"
    clean, types = PIISanitizer.sanitize(text)
    assert "[REDACTED_AWS_KEY]" in clean
    assert "[REDACTED_GITHUB_PAT]" in clean
    assert "AKIAIOSFODNN7EXAMPLE" not in clean


def test_export_watermark_generates_cryptographic_seal():
    wm = generate_export_watermark("team-defense-01", "chief-sre@defense.internal", "Radar Guidance Manual")
    assert len(wm["seal_hash"]) == 64
    assert "CLASSIFIED / SOVEREIGN AIR-GAPPED EXPORT" in wm["header_banner"]
