"""app/config/settings.py — Sovereign Air-Gapped Appliance Configuration.

This module defines all configuration parameters using Pydantic Settings.
In accordance with FortressStack's sovereign mandate:
1. Default mode is strictly AIRGAP_LOCAL (external egress is physically blocked).
2. Ports are deterministically assigned (Backend :8096, Frontend :5178, Ollama :11434).
3. Secret keys and credentials are read strictly from environment variables.
"""

from __future__ import annotations
from typing import List, Set
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Immutable typed configuration for FortressStack V2."""

    app_name: str = "FortressStack V2 — Sovereign Air-Gapped AI Gateway"
    app_version: str = "2.0.0"
    app_port: int = 8096
    app_host: str = "0.0.0.0"
    frontend_port: int = 5178

    # Air-Gap & Zero-Egress Rules
    airgap_mode: bool = True  # When True, all requests must resolve strictly to localhost/LAN
    allow_external_egress: bool = False  # Hard safety switch; must remain False in production
    allowed_local_hosts: List[str] = [
        "localhost",
        "127.0.0.1",
        "::1",
        "0.0.0.0",
        "ollama",
        "10.0.0.",
        "192.168.",
        "172.16.",
    ]

    # Database & Storage
    database_url: str = "sqlite:///./backend/data/fortress.db"
    enable_wal_mode: bool = True

    # Local Ollama Inference Runtime
    ollama_base_url: str = "http://127.0.0.1:11434"
    default_chat_model: str = "qwen2.5:14b"
    default_embedding_model: str = "nomic-embed-text"
    fallback_model: str = "llama3.3:70b-q4"

    # Hardware & VRAM Allocation Thresholds
    min_vram_gb_required: float = 12.0
    enable_cpu_avx512_fallback: bool = True

    # Data Loss Prevention (DLP) & Classification
    block_top_secret_egress: bool = True
    enforce_pii_redaction_before_inference: bool = True

    # Rate Limiting & Quotas
    default_rpm_limit: int = 120
    default_token_quota_monthly: int = 10_000_000

    class Config:
        env_prefix = "FORTRESS_"
        case_sensitive = False


settings = Settings()
