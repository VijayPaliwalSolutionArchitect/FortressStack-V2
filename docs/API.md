# FortressStack V2 — OpenAPI Specification & API Reference

All requests must be served over `http://127.0.0.1:8096`. In production, Caddy provides wildcard mTLS termination.

---

## 1. Chat Completions (OpenAI Compatible)

### `POST /v1/chat/completions`
Dispatches chat generation to local sovereign models with automatic PII sanitization and egress blocking.

#### Headers
* `Authorization: Bearer fs_sec_<token>` (Required)
* `Content-Type: application/json`

#### Request Body
```json
{
  "model": "qwen2.5:14b",
  "pool": "balanced",
  "messages": [
    {"role": "system", "content": "You are a sovereign intelligence analyst."},
    {"role": "user", "content": "Analyze orbital trajectory."}
  ],
  "temperature": 0.2,
  "max_tokens": 1024
}
```

#### Response (200 OK)
```json
{
  "id": "chatcmpl-a1b2c3d4e5f6",
  "object": "chat.completion",
  "created": 1732629600,
  "model": "qwen2.5:14b",
  "choices": [
    {
      "index": 0,
      "message": {
        "role": "assistant",
        "content": "Trajectory parameters are nominal."
      },
      "finish_reason": "stop"
    }
  ],
  "usage": {
    "prompt_tokens": 18,
    "completion_tokens": 36,
    "total_tokens": 54
  },
  "fortress_metadata": {
    "airgap_egress_verified": true,
    "classification_level": "UNCLASSIFIED",
    "redacted_pii_types": [],
    "pool_used": "balanced"
  }
}
```

---

## 2. Multi-Tenant Teams & Quotas

* `GET /api/v1/teams` — List active teams and monthly quota consumption.
* `POST /api/v1/teams` — Provision a new tenant team.
* `POST /api/v1/teams/{team_id}/keys` — Generate a scoped Bearer API key (`fs_sec_...`).

---

## 3. Sovereign Document Vault (RAG)

* `POST /api/v1/documents/ingest` — Ingest, chunk (512 tokens), and compute local embeddings.
* `POST /api/v1/documents/search` — Top-k vector retrieval with strict tenant isolation.

---

## 4. Cryptographic Audit Ledger

* `GET /api/v1/audit/logs?limit=50` — List append-only audit entries.
* `GET /api/v1/audit/verify` — Validate continuous SHA-256 hash chaining.
