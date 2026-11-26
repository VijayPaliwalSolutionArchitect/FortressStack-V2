"""app/database/schema.py — Relational Database Schema DDL.

Defines the relational tables for FortressStack V2:
1. `teams` — Multi-tenant team accounts with monthly token quotas and spend caps.
2. `api_keys` — Scoped Bearer API tokens with permissions and rate-limit allocations.
3. `models` — Local model registry tracking weights, quantization, and GPU VRAM footprint.
4. `documents` — Sovereign RAG document corpora stored locally.
5. `document_chunks` — Deterministic 512-token chunks with local vector embeddings.
6. `audit_logs` — Cryptographic append-only compliance log chained with SHA-256 hashes.
"""

DDL_STATEMENTS = [
    # 1. Multi-Tenant Teams Table
    """
    CREATE TABLE IF NOT EXISTS teams (
        id TEXT PRIMARY KEY,
        name TEXT NOT NULL UNIQUE,
        description TEXT,
        monthly_token_quota INTEGER NOT NULL DEFAULT 10000000,
        tokens_used_this_month INTEGER NOT NULL DEFAULT 0,
        rate_limit_rpm INTEGER NOT NULL DEFAULT 120,
        is_active INTEGER NOT NULL DEFAULT 1,
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL
    );
    """,

    # 2. Scoped API Keys Table
    """
    CREATE TABLE IF NOT EXISTS api_keys (
        id TEXT PRIMARY KEY,
        team_id TEXT NOT NULL,
        key_hash TEXT NOT NULL UNIQUE,
        key_prefix TEXT NOT NULL,
        label TEXT NOT NULL,
        role TEXT NOT NULL DEFAULT 'DEVELOPER', -- DEVELOPER, COMPLIANCE_OFFICER, ADMIN
        rate_limit_rpm INTEGER NOT NULL DEFAULT 60,
        is_active INTEGER NOT NULL DEFAULT 1,
        created_at TEXT NOT NULL,
        last_used_at TEXT,
        FOREIGN KEY (team_id) REFERENCES teams(id) ON DELETE CASCADE
    );
    """,

    # 3. Local Model Registry Table
    """
    CREATE TABLE IF NOT EXISTS models (
        id TEXT PRIMARY KEY,
        name TEXT NOT NULL UNIQUE,
        family TEXT NOT NULL,                -- qwen, llama, mistral, nomic
        parameter_size TEXT NOT NULL,        -- 14B, 70B, 8B
        quantization TEXT NOT NULL,          -- Q4_K_M, Q8_0, FP16
        vram_required_gb REAL NOT NULL,      -- e.g. 8.5 GB
        is_embedding INTEGER NOT NULL DEFAULT 0,
        is_downloaded INTEGER NOT NULL DEFAULT 1,
        status TEXT NOT NULL DEFAULT 'READY', -- READY, DOWNLOADING, OFFLINE
        created_at TEXT NOT NULL
    );
    """,

    # 4. Sovereign RAG Documents Table
    """
    CREATE TABLE IF NOT EXISTS documents (
        id TEXT PRIMARY KEY,
        team_id TEXT NOT NULL,
        title TEXT NOT NULL,
        filename TEXT NOT NULL,
        mime_type TEXT NOT NULL DEFAULT 'text/markdown',
        classification_level TEXT NOT NULL DEFAULT 'UNCLASSIFIED', -- UNCLASSIFIED, CONFIDENTIAL, SECRET, TOP_SECRET
        total_chunks INTEGER NOT NULL DEFAULT 0,
        file_size_bytes INTEGER NOT NULL DEFAULT 0,
        sha256_hash TEXT NOT NULL,
        created_at TEXT NOT NULL,
        FOREIGN KEY (team_id) REFERENCES teams(id) ON DELETE CASCADE
    );
    """,

    # 5. Deterministic Document Chunks Table
    """
    CREATE TABLE IF NOT EXISTS document_chunks (
        id TEXT PRIMARY KEY,
        document_id TEXT NOT NULL,
        team_id TEXT NOT NULL,
        chunk_index INTEGER NOT NULL,
        content TEXT NOT NULL,
        embedding_json TEXT NOT NULL,       -- JSON array of float dimensions
        token_count INTEGER NOT NULL,
        created_at TEXT NOT NULL,
        FOREIGN KEY (document_id) REFERENCES documents(id) ON DELETE CASCADE
    );
    """,

    # 6. Cryptographic Append-Only Audit Trail Table
    """
    CREATE TABLE IF NOT EXISTS audit_logs (
        id TEXT PRIMARY KEY,
        timestamp TEXT NOT NULL,
        team_id TEXT,
        actor TEXT NOT NULL,
        action TEXT NOT NULL,               -- chat_completion, model_download, document_ingest, egress_block
        resource_id TEXT,
        status TEXT NOT NULL,               -- ALLOWED, BLOCKED, FAILED
        egress_destination TEXT,            -- target host
        dlp_violations_detected TEXT,       -- comma-separated violations or 'none'
        prev_hash TEXT NOT NULL,            -- Hash of previous log row (SHA256 chain)
        row_hash TEXT NOT NULL              -- SHA256(timestamp + actor + action + prev_hash)
    );
    """
]
