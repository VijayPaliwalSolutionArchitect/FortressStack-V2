"""backend/tests/test_teams_and_quotas.py — Team management, API keys, and token quota tests."""

def test_list_seeded_teams(client):
    res = client.get("/api/v1/teams")
    assert res.status_code == 200
    teams = res.json()
    assert len(teams) >= 1
    assert any(t["id"] == "team-defense-01" for t in teams)


def test_create_new_team(client):
    res = client.post("/api/v1/teams", json={
        "name": "Naval Intelligence Division",
        "description": "Tactical submarine navigation group",
        "monthly_quota": 5_000_000,
        "rate_limit_rpm": 90,
    })
    assert res.status_code == 200
    data = res.json()
    assert data["name"] == "Naval Intelligence Division"
    assert data["monthly_token_quota"] == 5_000_000


def test_generate_team_api_key(client):
    res = client.post("/api/v1/teams/team-defense-01/keys", json={
        "label": "Tactical SRE Worker Key",
        "role": "DEVELOPER",
        "rate_limit_rpm": 60,
    })
    assert res.status_code == 200
    data = res.json()
    assert "raw_token" in data
    assert data["raw_token"].startswith("fs_sec_")
    assert data["label"] == "Tactical SRE Worker Key"


def test_token_deduction_and_quota_tracking(client):
    team_repo = client.app.state.team_repo
    initial_team = team_repo.get_team("team-defense-01")
    initial_used = initial_team["tokens_used_this_month"]

    success = team_repo.deduct_tokens("team-defense-01", 500)
    assert success is True

    updated_team = team_repo.get_team("team-defense-01")
    assert updated_team["tokens_used_this_month"] == initial_used + 500


def test_token_deduction_rejects_exceeded_quota(client):
    team_repo = client.app.state.team_repo
    # Attempt deducting more than monthly quota
    success = team_repo.deduct_tokens("team-defense-01", 999_999_999)
    assert success is False
