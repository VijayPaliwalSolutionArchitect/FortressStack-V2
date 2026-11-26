# FortressStack V2 — Architectural Flowcharts & State Machines

## 1. Zero-Egress Assertion & Firewall Pipeline

```mermaid
flowchart TD
    A["Incoming API Request\n(/v1/chat/completions)"] --> B{"Bearer Key Valid?"}
    B -- No --> C["HTTP 401 / 403 Forbidden"]
    B -- Yes --> D{"Rate Limit Exceeded?\n(RPM Threshold)"}
    D -- Yes --> E["HTTP 429 Too Many Requests"]
    D -- No --> F{"Monthly Quota\nRemaining?"}
    F -- No --> G["HTTP 402 Payment Required\n(Audit Budget Block)"]
    F -- Yes --> H["DLP Scan & Classification Engine"]
    H --> I["PII & Credentials Sanitizer"]
    I --> J{"Assert Local Destination\n(egress_guard.py)"}
    J -- External Host Detected --> K["Raise ExternalEgressError\n(Terminate & Audit Alert)"]
    J -- Localhost / LAN Verified --> L["Local Model Router\n(Ollama / AVX-512)"]
    L --> M["Deduct Consumed Tokens"]
    M --> N["Append Chained Audit Log (SHA-256)"]
    N --> O["Return OpenAI-Compatible JSON"]
```

---

## 2. Sovereign RAG Ingestion & Semantic Retrieval

```mermaid
flowchart LR
    A["Raw Document\n(MD / TXT)"] --> B["Document Parser"]
    B --> C["Semantic Chunker\n(512 Tokens / 64 Overlap)"]
    C --> D["Local Embedder\n(64-dim nomic feature hash)"]
    D --> E[("SQLite WAL\n(document_chunks)")]
    
    Q["User Query"] --> F["Local Embedder"]
    F --> G["Cosine Similarity Search\n(Strict team_id filter)"]
    E --> G
    G --> H["Ranked Matches (Score >= 0.25)"]
```

---

## 3. Cryptographic Audit Chain Continuity

```mermaid
flowchart LR
    G["Genesis Hash\n(0000...0000)"] --> L1["Log Row 1\nSHA256(Genesis + Data1)"]
    L1 --> L2["Log Row 2\nSHA256(Row1_Hash + Data2)"]
    L2 --> L3["Log Row 3\nSHA256(Row2_Hash + Data3)"]
    L3 --> LN["Latest Record\n(Chain Intact)"]
```
