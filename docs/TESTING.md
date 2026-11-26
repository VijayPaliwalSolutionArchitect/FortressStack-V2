# FortressStack V2 — Testing Methodology & Verification Guide

## 1. Overview
The test suite ensures enterprise-grade reliability across 44 automated tests and 4 release gates.

## 2. Test Execution
```bash
# Run full Pytest suite:
cd backend
python -m pytest tests/ -v

# Run Hard Release Evals Gate:
cd ..
python -m evals.run_evals
```

## 3. Test Modules Summary

| Module | Description | Test Count |
| :--- | :--- | :--- |
| `test_airgap_egress_guard.py` | Egress assertions, blocking OpenAI/Anthropic/public IPs | 6 |
| `test_teams_and_quotas.py` | Multi-tenant team CRUD, API keys, quota exhaustion | 5 |
| `test_rate_limiter.py` | Sliding window token bucket RPM limits | 4 |
| `test_dlp_and_classification.py` | National security classification & PII sanitization | 6 |
| `test_sovereign_rag.py` | Chunking, local embeddings, vector similarity search | 5 |
| `test_v1_chat_completions.py` | OpenAI standard endpoints, 401/402/403/429 status codes | 6 |
| `test_model_registry_and_hardware.py` | VRAM allocation, hardware sensors, quantization | 4 |
| `test_audit_trail_and_chain_integrity.py` | SHA-256 chain verification and append-only ledger | 4 |
| `test_probes_and_admin_stats.py` | Health, readiness, and telemetry stats | 4 |
| **Total** | | **44 Passed (100%)** |
