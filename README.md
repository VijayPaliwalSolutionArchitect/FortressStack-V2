# 🛡️ FortressStack V2 — Sovereign Air-Gapped AI Gateway

[![CI](https://github.com/VijayPaliwalSolutionArchitect/FortressStack-V2/actions/workflows/ci.yml/badge.svg)](https://github.com/VijayPaliwalSolutionArchitect/FortressStack-V2/actions/workflows/ci.yml)
[![Tests: 44 Passed](https://img.shields.io/badge/tests-44%20passed-brightgreen.svg)](#)
[![Evals: 4/4 Passed](https://img.shields.io/badge/evals-4%2F4%20passed-brightgreen.svg)](#)
[![Air-Gap Mandate](https://img.shields.io/badge/Security-Zero%20Cloud%20Egress-emerald.svg)](#)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](#)
[![React 18](https://img.shields.io/badge/react-18.3-61dafb.svg)](#)

> **Enterprise Sovereign AI Gateway:** Self-hosted on-prem AI gateway pairing local LLM runtimes (Ollama / AVX-512) with a governed OpenAI-compatible gateway (`:8096`), strict zero-cloud-egress assertions, multi-tenant token budgets, sovereign RAG, pre-inference DLP sanitization, and SHA-256 chained compliance auditing.

---

## 🌟 Key Capabilities
* **100% Sovereign Air-Gap Mandate:** Physical and software-defined network isolation (`assert_local()`). Attempts to reach external cloud AI APIs raise `ExternalEgressError` and terminate immediately.
* **OpenAI-Compatible Gateway (`/v1/chat/completions`):** Drop-in replacement for OpenAI API clients on port `:8096`.
* **5-Pool Local Model Routing:** Routes inference across `fast` (Mistral 8B), `balanced` (Qwen 14B), `high_reasoning` (Llama 70B), `embeddings` (nomic), and `cpu_offline` (AVX-512).
* **Pre-Inference DLP & Classification:** Scans prompts for national security markings (`TOP SECRET`, `SECRET`, `CONFIDENTIAL`) and redacts PII/credentials before inference.
* **Sovereign RAG Document Vault:** Local document ingestion, 512-token semantic chunking, and local cosine vector retrieval with strict multi-tenant isolation.
* **Cryptographic Append-Only Audit Ledger:** Every request is cryptographically chained with SHA-256 hashes for forensic compliance verification.

---

## 🚀 Quick Start

### 1. Backend Service (Port :8096)
```bash
cd backend
pip install -r requirements.txt
python -m uvicorn app.main:app --port 8096 --reload
```

### 2. Frontend Workstation (Port :5178)
```bash
cd frontend
npm install
npm run dev
```

### 3. Run Automated 44-Test Suite & Hard Evals Gate
```bash
cd backend
python -m pytest tests/ -v
python ../evals/run_evals.py
```
