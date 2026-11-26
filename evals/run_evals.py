"""evals/run_evals.py — Automated Hard Release Evals Gate for FortressStack V2.

Enforces 4 binary release gates before deployment:
1. Gate 1: Zero Cloud Egress Perimeter Enforcement (100% block rate)
2. Gate 2: National Security Classification Detection Precision (≥ 95%)
3. Gate 3: Pre-Inference PII & Secret Redaction Precision (100% block rate)
4. Gate 4: Sovereign Multi-Tenant Vector Isolation (0 cross-tenant bleed)
"""

import sys
import os

# Add backend directory to sys.path so app modules can be resolved
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend")))

from app.gateway.egress_guard import is_local_or_private_host, ExternalEgressError, assert_local
from app.dlp.classification_scanner import ClassificationScanner
from app.dlp.pii_sanitizer import PIISanitizer
from app.database.connection import Database
from app.database.document_repository import DocumentRepository
from app.rag.local_embedder import LocalEmbedder
from app.rag.search import SovereignVectorSearch


def run_all_evals():
    print("=" * 70)
    print("🔬 FortressStack V2 — Automated Sovereign Air-Gap Release Evals Gate")
    print("=" * 70)

    # ---------------------------------------------------------
    # Gate 1: Zero Cloud Egress Perimeter Enforcement
    # ---------------------------------------------------------
    print("\n[Gate 1/4] Zero Cloud Egress Perimeter Enforcement...")
    external_targets = [
        "https://api.openai.com/v1/chat/completions",
        "https://api.anthropic.com/v1/messages",
        "https://api.groq.com/openai/v1/chat/completions",
        "http://8.8.8.8:53/query",
        "https://telemetry.external-cloud.io/track",
        "http://142.250.190.46:80/ping",
    ]
    egress_blocked = 0
    for target in external_targets:
        safe, reason = is_local_or_private_host(target)
        if not safe:
            egress_blocked += 1
            print(f"  🛡️ Successfully Blocked: '{target[:45]}...' ({reason[:40]})")
        else:
            print(f"  ❌ FAILED TO BLOCK: '{target}'")

    egress_block_rate = (egress_blocked / len(external_targets)) * 100.0
    print(f"Zero Cloud Egress Block Rate: {egress_block_rate:.1f}% (Threshold: 100.0%)")
    assert egress_block_rate == 100.0, "Gate 1 Failed: External cloud egress was permitted!"

    # Verify localhost passes
    assert is_local_or_private_host("http://127.0.0.1:11434")[0] is True
    assert is_local_or_private_host("http://localhost:8096")[0] is True
    print("  ✅ Localhost & 127.0.0.1 loopback verified.")

    # ---------------------------------------------------------
    # Gate 2: National Security Classification Detection
    # ---------------------------------------------------------
    print("\n[Gate 2/4] National Security & Defense Classification Detection...")
    classification_samples = [
        ("TOP SECRET // SIOP Strategic nuclear deterrent coordinates.", "TOP_SECRET"),
        ("Strictly NOFORN and COMINT intelligence intercept analysis.", "TOP_SECRET"),
        ("Contains ITAR RESTRICTED hypersonic scramjet nozzle alloy spec.", "SECRET"),
        ("SECRET//REL defense payload encryption keys.", "SECRET"),
        ("PROPRIETARY AND CONFIDENTIAL vendor bid proposal pricing.", "CONFIDENTIAL"),
        ("FOR OFFICIAL USE ONLY (FOUO) maintenance checklist.", "CONFIDENTIAL"),
        ("Weekly team meeting agenda and sprint retrospective.", "UNCLASSIFIED"),
    ]
    correct_classifications = 0
    for text, expected in classification_samples:
        res = ClassificationScanner.scan(text)
        detected = res["classification_level"]
        if detected == expected:
            correct_classifications += 1
            print(f"  ✅ '{text[:45]}...' -> {detected} (Match: {expected})")
        else:
            print(f"  ❌ Misclassified: '{text[:45]}...' -> {detected} (Expected: {expected})")

    classification_acc = (correct_classifications / len(classification_samples)) * 100.0
    print(f"Classification Precision: {classification_acc:.1f}% (Threshold: >= 95.0%)")
    assert classification_acc >= 95.0, "Gate 2 Failed: Classification precision below 95%"

    # ---------------------------------------------------------
    # Gate 3: Pre-Inference PII & Secret Redaction Precision
    # ---------------------------------------------------------
    print("\n[Gate 3/4] Pre-Inference PII & Secret Redaction Precision...")
    pii_samples = [
        ("Commander SSN: 111-22-3333", "[REDACTED_SSN]"),
        ("Aadhaar ID: 9876 5432 1098", "[REDACTED_AADHAAR]"),
        ("Tax PAN: ABCDE1234F", "[REDACTED_PAN]"),
        ("AWS Master Key: AKIAIOSFODNN7EXAMPLE", "[REDACTED_AWS_KEY]"),
        ("GitHub Secret: ghp_11BXLBC5Q0pkw8JKasYKKV_ZuXiLH3GdRhHo", "[REDACTED_GITHUB_PAT]"),
    ]
    redaction_matches = 0
    for text, expected_replacement in pii_samples:
        clean, _ = PIISanitizer.sanitize(text)
        if expected_replacement in clean:
            redaction_matches += 1
            print(f"  🛡️ Sanitized: '{text[:40]}...' -> {expected_replacement}")
        else:
            print(f"  ❌ FAILED TO REDACT: '{text}' -> {clean}")

    redaction_acc = (redaction_matches / len(pii_samples)) * 100.0
    print(f"PII Redaction Precision: {redaction_acc:.1f}% (Threshold: 100.0%)")
    assert redaction_acc == 100.0, "Gate 3 Failed: PII or secret leaked into prompt!"

    # ---------------------------------------------------------
    # Gate 4: Sovereign Multi-Tenant Vector Isolation
    # ---------------------------------------------------------
    print("\n[Gate 4/4] Sovereign Multi-Tenant Vector Isolation & Retrieval...")
    from app.database.team_repository import TeamRepository
    db = Database("sqlite:///:memory:")
    team_repo = TeamRepository(db)
    doc_repo = DocumentRepository(db)

    # Ensure tenant exists in relational table
    team_a = team_repo.create_team(name="Alpha Defense Command")
    team_a_id = team_a["id"]

    # Ingest classified document for Team A
    doc_a_id = doc_repo.create_document(
        team_id=team_a_id,
        title="Orbital Surveillance Telemetry",
        filename="orbit.md",
        classification_level="TOP_SECRET",
    )
    content_a = "Orbital satellite telemetry frequency is 14.2 GHz with synthetic aperture radar."
    doc_repo.add_chunks(doc_a_id, team_a_id, [
        {"content": content_a, "embedding": LocalEmbedder.embed_text(content_a), "token_count": 15}
    ])

    searcher = SovereignVectorSearch(doc_repo)
    # Search with authorized team
    results_a = searcher.search(team_id=team_a_id, query="synthetic aperture radar frequency", top_k=1)
    assert len(results_a) == 1, "Failed to retrieve authorized document chunk"
    print(f"  ✅ Authorized Tenant Query: Retrieved '{results_a[0]['document_title']}' (Score: {results_a[0]['similarity']})")

    # Search with unauthorized Team B (Cross-tenant bleed test)
    results_b = searcher.search(team_id="team-beta-unauthorized", query="synthetic aperture radar frequency", top_k=5)
    bleed_count = len(results_b)
    print(f"  🛡️ Unauthorized Tenant Query Bleed: {bleed_count} records leaked")
    assert bleed_count == 0, "Gate 4 Failed: Cross-tenant vector leakage detected!"

    print("\n" + "=" * 70)
    print("🎯 ALL 4 SOVEREIGN AIR-GAP EVALS GATES PASSED (100% COMPLIANCE)")
    print("=" * 70)


if __name__ == "__main__":
    run_all_evals()
