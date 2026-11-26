"""backend/tests/test_v1_chat_completions.py — OpenAI-compatible chat completions endpoint tests."""

def test_v1_chat_completion_success(client, auth_headers):
    res = client.post(
        "/v1/chat/completions",
        json={
            "model": "qwen2.5:14b",
            "messages": [
                {"role": "system", "content": "You are a sovereign defense assistant."},
                {"role": "user", "content": "Explain aerodynamic drag at transonic velocity."},
            ],
            "pool": "balanced",
        },
        headers=auth_headers
    )
    assert res.status_code == 200
    data = res.json()
    assert data["object"] == "chat.completion"
    assert len(data["choices"]) > 0
    assert "fortress_metadata" in data
    assert data["fortress_metadata"]["airgap_egress_verified"] is True


def test_v1_chat_missing_auth_header_401(client):
    res = client.post(
        "/v1/chat/completions",
        json={"messages": [{"role": "user", "content": "Hello"}]}
    )
    assert res.status_code == 401


def test_v1_chat_invalid_api_key_403(client):
    res = client.post(
        "/v1/chat/completions",
        json={"messages": [{"role": "user", "content": "Hello"}]},
        headers={"Authorization": "Bearer fs_sec_invalid_dummy_token_999"}
    )
    assert res.status_code == 403


def test_v1_chat_auto_redacts_pii(client, auth_headers):
    res = client.post(
        "/v1/chat/completions",
        json={
            "messages": [
                {"role": "user", "content": "User SSN is 123-45-6789 and AWS key is AKIAIOSFODNN7EXAMPLE."},
            ]
        },
        headers=auth_headers
    )
    assert res.status_code == 200
    data = res.json()
    redacted_types = data["fortress_metadata"]["redacted_pii_types"]
    assert "REDACTED_SSN" in redacted_types or "REDACTED_AWS_KEY" in redacted_types


def test_v1_chat_exhausted_quota_returns_402(client):
    team_repo = client.app.state.team_repo
    # Artificially exhaust quota for a new test team
    t = team_repo.create_team(name="Exhausted Quota Unit", monthly_quota=100)
    key_info = team_repo.create_api_key(team_id=t["id"], label="Test Exhausted Key")
    team_repo.deduct_tokens(t["id"], 100)  # max out quota

    res = client.post(
        "/v1/chat/completions",
        json={"messages": [{"role": "user", "content": "Hello after quota"}]},
        headers={"Authorization": f"Bearer {key_info['raw_token']}"}
    )
    assert res.status_code == 402
    assert "Monthly token quota" in res.json()["detail"]


def test_v1_chat_rate_limit_returns_429(client):
    team_repo = client.app.state.team_repo
    t = team_repo.create_team(name="Rate Limited Unit", monthly_quota=10_000_000)
    key_info = team_repo.create_api_key(team_id=t["id"], label="Tight RPM Key", rate_limit_rpm=2)
    auth = {"Authorization": f"Bearer {key_info['raw_token']}"}

    # First 2 should succeed
    client.post("/v1/chat/completions", json={"messages": [{"role": "user", "content": "1"}]}, headers=auth)
    client.post("/v1/chat/completions", json={"messages": [{"role": "user", "content": "2"}]}, headers=auth)

    # 3rd should fail with 429
    res3 = client.post("/v1/chat/completions", json={"messages": [{"role": "user", "content": "3"}]}, headers=auth)
    assert res3.status_code == 429
    assert "Rate limit exceeded" in res3.json()["detail"]
