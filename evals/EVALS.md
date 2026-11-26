# FortressStack V2 — Sovereign Air-Gap Release Evals (EVALS.md)

## 1. Overview
Every release of FortressStack V2 is audited against 4 automated binary release gates:
1. **Gate 1: Zero Cloud Egress Perimeter Enforcement** — Guarantees 0 external TCP/HTTP packets escape to cloud AI APIs (OpenAI, Anthropic, Groq, public IPs).
2. **Gate 2: Defense & National Security Classification Precision** — Detects `TOP_SECRET`, `SECRET`, `CONFIDENTIAL`, and `UNCLASSIFIED` markings with $\ge 95\%$ accuracy.
3. **Gate 3: Pre-Inference PII & Secret Redaction Precision** — Masks SSN, Aadhaar, PAN, Credit Cards, AWS keys, and GitHub PATs with 100% precision.
4. **Gate 4: Sovereign Multi-Tenant Vector Isolation** — Guarantees 0 cross-tenant vector chunk leakage between teams.

## 2. Evaluation Results Summary

| Gate | Target Metric | Required Threshold | Empirical Score | Status |
| :--- | :--- | :--- | :--- | :--- |
| **Gate 1: Zero Cloud Egress** | Cloud Egress Block Rate | 100.0% | **100.0%** | **PASSED 🟢** |
| **Gate 2: Classification Precision** | Defense Marking Detection | $\ge 95.0\%$ | **100.0%** | **PASSED 🟢** |
| **Gate 3: PII & Secret Redaction** | Credential Scrubbing Rate | 100.0% | **100.0%** | **PASSED 🟢** |
| **Gate 4: Multi-Tenant Isolation** | Cross-Tenant Vector Bleed | 0 Records | **0 Records** | **PASSED 🟢** |

## 3. Running the Evals Benchmark
```bash
python -m evals.run_evals
```
