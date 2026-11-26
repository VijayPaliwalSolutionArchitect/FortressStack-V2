"""backend/tests/test_probes_and_admin_stats.py — Health probes and appliance telemetry tests."""

def test_health_endpoint(client):
    res = client.get("/health")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "ok"
    assert data["airgap_mode"] is True
    assert data["zero_egress_enforced"] is True


def test_healthz_endpoint(client):
    res = client.get("/healthz")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"


def test_readyz_endpoint(client):
    res = client.get("/readyz")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "ready"
    assert data["airgap_perimeter"] == "intact"


def test_admin_stats_overview(client):
    res = client.get("/api/v1/admin/stats")
    assert res.status_code == 200
    data = res.json()
    assert data["appliance"] == "FortressStack V2"
    assert data["airgap_mode"] is True
    assert data["active_teams_count"] >= 1
    assert data["ports"]["backend"] == 8096
    assert data["ports"]["frontend"] == 5178
