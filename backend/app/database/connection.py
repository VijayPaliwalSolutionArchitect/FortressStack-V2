"""app/database/connection.py — Database connection manager with SQLite WAL mode.

Ensures high concurrency, transactional guarantees, and seed records
for sovereign air-gap operations.
"""

from __future__ import annotations
import sqlite3
import os
import hashlib
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from pathlib import Path

from .schema import DDL_STATEMENTS


class Database:
    """SQLite database wrapper configured for high-concurrency WAL mode."""

    def __init__(self, db_url: str = "sqlite:///./backend/data/fortress.db"):
        if db_url.startswith("sqlite:///"):
            self.db_path = db_url.replace("sqlite:///", "")
        else:
            self.db_path = db_url

        # Ensure directory exists if path contains directories
        if self.db_path != ":memory:":
            db_dir = os.path.dirname(self.db_path)
            if db_dir:
                os.makedirs(db_dir, exist_ok=True)

        self._conn = sqlite3.connect(self.db_path, check_same_thread=False)
        self._conn.row_factory = sqlite3.Row

        # Enable Write-Ahead Logging (WAL) and foreign keys for high throughput
        if self.db_path != ":memory:":
            self._conn.execute("PRAGMA journal_mode=WAL;")
        self._conn.execute("PRAGMA foreign_keys=ON;")

        self._initialize_schema()
        self._seed_default_data()

    def _initialize_schema(self):
        """Execute DDL table definitions."""
        with self._conn:
            for ddl in DDL_STATEMENTS:
                self._conn.execute(ddl)

    def _seed_default_data(self):
        """Seed default sovereign models and demo defense/compliance team."""
        now = datetime.now(timezone.utc).isoformat()
        with self._conn:
            # 1. Seed Default Team: Sovereign Defense Corp
            self._conn.execute(
                """
                INSERT OR IGNORE INTO teams (id, name, description, monthly_token_quota, tokens_used_this_month, rate_limit_rpm, is_active, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    "team-defense-01",
                    "Aerospace & Defense Intelligence",
                    "Regulated aerospace engineering group requiring zero cloud egress",
                    10_000_000,
                    145_200,
                    120,
                    1,
                    now,
                    now,
                )
            )

            # 2. Seed Default API Key (Prefix: fs_sec_...)
            key_raw = "fs_sec_99a8b7c6d5e4f3a2b1c0"
            key_hash = hashlib.sha256(key_raw.encode("utf-8")).hexdigest()
            self._conn.execute(
                """
                INSERT OR IGNORE INTO api_keys (id, team_id, key_hash, key_prefix, label, role, rate_limit_rpm, is_active, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    "key-defense-master",
                    "team-defense-01",
                    key_hash,
                    "fs_sec_99a8b...",
                    "Primary On-Prem Gateway Key",
                    "ADMIN",
                    120,
                    1,
                    now,
                )
            )

            # 3. Seed Sovereign Local Model Registry
            models = [
                ("model-qwen-14b", "qwen2.5:14b", "qwen", "14B", "Q4_K_M", 8.9, 0, 1, "READY", now),
                ("model-llama-70b", "llama3.3:70b", "llama", "70B", "Q4_K_M", 38.5, 0, 1, "READY", now),
                ("model-mistral-8b", "mistral:8b-instruct", "mistral", "8B", "Q8_0", 8.2, 0, 1, "READY", now),
                ("model-nomic-embed", "nomic-embed-text", "nomic", "137M", "FP16", 0.6, 1, 1, "READY", now),
            ]
            for m in models:
                self._conn.execute(
                    """
                    INSERT OR IGNORE INTO models (id, name, family, parameter_size, quantization, vram_required_gb, is_embedding, is_downloaded, status, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    m
                )

    def execute(self, sql: str, params: tuple = ()) -> sqlite3.Cursor:
        return self._conn.execute(sql, params)

    def commit(self):
        self._conn.commit()

    def close(self):
        try:
            self._conn.close()
        except Exception:
            pass
