"""backend/tests/test_audit_trail_and_chain_integrity.py — Immutable cryptographic audit ledger tests."""

def test_audit_logs_endpoint(client):
    res = client.get("/api/v1/audit/logs?limit=10")
    assert res.status_code == 200
    logs = res.json()
    assert isinstance(logs, list)


def test_audit_chain_verification_intact(client):
    res = client.get("/api/v1/audit/verify")
    assert res.status_code == 200
    data = res.json()
    assert data["verified"] is True
    assert data["status"] in ["CHAIN_INTACT_VERIFIED", "EMPTY_GENESIS"]


def test_audit_logging_creates_sha256_hash(client):
    audit_repo = client.app.state.audit_repo
    log_id = audit_repo.log_event(
        actor="lead-officer@defense.internal",
        action="egress_check",
        status="ALLOWED",
        egress_destination="127.0.0.1",
    )
    logs = audit_repo.list_logs(limit=1)
    assert len(logs) == 1
    assert logs[0]["id"] == log_id
    assert len(logs[0]["row_hash"]) == 64
    assert len(logs[0]["prev_hash"]) == 64


def test_audit_chain_integrity_after_multiple_events(client):
    audit_repo = client.app.state.audit_repo
    for i in range(5):
        audit_repo.log_event(
            actor=f"worker-{i}",
            action="rag_search",
            status="ALLOWED"
        )
    verification = audit_repo.verify_chain_integrity()
    assert verification["verified"] is True
    assert verification["total_records"] >= 5
