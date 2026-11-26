"""backend/tests/test_model_registry_and_hardware.py — Local model inventory & hardware sensor tests."""

def test_list_local_models(client):
    res = client.get("/api/v1/models")
    assert res.status_code == 200
    models = res.json()
    assert len(models) >= 4
    names = [m["name"] for m in models]
    assert "qwen2.5:14b" in names
    assert "llama3.3:70b" in names
    assert "nomic-embed-text" in names


def test_model_vram_and_quantization_fields(client):
    res = client.get("/api/v1/models")
    qwen = next(m for m in res.json() if m["name"] == "qwen2.5:14b")
    assert qwen["parameter_size"] == "14B"
    assert qwen["quantization"] == "Q4_K_M"
    assert qwen["vram_required_gb"] == 8.9


def test_hardware_telemetry_endpoint(client):
    res = client.get("/api/v1/models/hardware")
    assert res.status_code == 200
    hw = res.json()
    assert hw["appliance_tier"] == "SOVEREIGN_ONPREM_AIRGAP"
    assert hw["total_vram_gb"] == 48.0
    assert hw["vram_utilization_percent"] > 0
    assert "AVX-512" in hw["cpu_instruction_sets"]
    assert hw["airgap_physical_status"] == "DISCONNECTED_ZERO_EGRESS"


def test_model_status_ready(client):
    res = client.get("/api/v1/models")
    ready_models = [m for m in res.json() if m["status"] == "READY"]
    assert len(ready_models) >= 4
