"""app/llm/router.py — 5-Pool Local Model Gateway & Budget Router."""

from __future__ import annotations
from typing import Dict, Any, List
from .ollama_client import OllamaClient


class LocalModelRouter:
    """Routes inference across 5 local sovereign model tiers."""

    POOLS = {
        "fast": {
            "model": "mistral:8b-instruct",
            "vram_gb": 8.2,
            "description": "High-throughput tactical queries & classification",
        },
        "balanced": {
            "model": "qwen2.5:14b",
            "vram_gb": 8.9,
            "description": "Primary enterprise workhorse for code, reasoning & RAG",
        },
        "high_reasoning": {
            "model": "llama3.3:70b",
            "vram_gb": 38.5,
            "description": "Complex defense intelligence analysis & multi-step synthesis",
        },
        "embeddings": {
            "model": "nomic-embed-text",
            "vram_gb": 0.6,
            "description": "Vector embedding generation for sovereign document vault",
        },
        "cpu_offline": {
            "model": "qwen2.5:14b-cpu-avx512",
            "vram_gb": 0.0,
            "description": "Air-gapped CPU fallback using AVX-512 vector acceleration",
        },
    }

    def __init__(self):
        self.client = OllamaClient()

    def resolve_model_for_pool(self, pool: str) -> str:
        pool_info = self.POOLS.get(pool, self.POOLS["balanced"])
        return pool_info["model"]

    async def route_chat(self, pool: str, messages: List[Dict[str, str]], temperature: float = 0.2) -> Dict[str, Any]:
        target_model = self.resolve_model_for_pool(pool)
        result = await self.client.generate_chat(model=target_model, messages=messages, temperature=temperature)
        result["pool_used"] = pool
        return result


global_local_router = LocalModelRouter()
