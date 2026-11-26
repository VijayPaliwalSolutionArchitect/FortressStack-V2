# FortressStack V2 — Technical Architecture & Sovereign Topology

## 1. Executive Architecture Summary

FortressStack V2 is an enterprise-grade sovereign AI gateway and document reasoning appliance designed specifically for defense contractors, government agencies, healthcare networks, and financial institutions requiring 100% air-gapped operations.

```
+---------------------------------------------------------------------------------------+
|                                  React 18 Workstation                                 |
|   [ Air-Gap Radar ]  [ Local Models & Chat ]  [ Teams & Quotas ]  [ Sovereign Vault ] |
+-------------------------------------------+-------------------------------------------+
                                            | REST / JSON (Port 8096)
+-------------------------------------------v-------------------------------------------+
|                          FastAPI Sovereign Gateway (:8096)                            |
|                     (assert_local() -> Zero Cloud Egress Guard)                       |
+-------------------------------------------+-------------------------------------------+
         |                                  |                                  |
+--------v---------+             +----------v----------+             +---------v--------+
| DLP & Sanitizer  |             | Sovereign RAG Vault |             | 5-Pool Router    |
| - Classification |             | - Semantic Chunking |             | - mistral:8b     |
| - PII Redactor   |             | - nomic Embeddings  |             | - qwen2.5:14b    |
| - Export Seal    |             | - Cosine Similarity |             | - llama3.3:70b   |
+--------+---------+             +----------+----------+             +---------+--------+
         |                                  |                                  |
+--------v----------------------------------v----------------------------------v--------+
|                           Persistent SQLite WAL Engine                                |
|  teams | api_keys | models | documents | document_chunks | audit_logs (SHA256 Chained) |
+---------------------------------------------------------------------------------------+
```

## 2. Zero-Egress Network Isolation (The Egress Guard)

Every outbound HTTP request initiated by the gateway is intercepted by `assert_local()`.
* **Allowed Hosts:** `127.0.0.1`, `localhost`, `0.0.0.0`, `10.0.0.0/8`, `192.168.0.0/16`.
* **Prohibited Destinations:** Any public internet IP or domain (`*.openai.com`, `*.anthropic.com`, `*.groq.com`, `.com`, `.io`, `.net`).
* **Enforcement:** If an external destination is detected, an `ExternalEgressError` is immediately raised, 0 packets leave the network interface, and the violation is committed to the immutable audit log.

## 3. Hardware Profile & Local Runtimes
* **Appliance Spec:** NVIDIA RTX 6000 Ada (48GB GDDR6 ECC).
* **Local Daemon:** Ollama (`http://127.0.0.1:11434`).
* **Fallback Mode:** Intel/AMD AVX-512 + AMX vector acceleration for offline CPU execution when GPU VRAM is saturated.
