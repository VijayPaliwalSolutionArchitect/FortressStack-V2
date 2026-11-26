"""app/rag/local_embedder.py — Sovereign local vector embedding generator."""

from __future__ import annotations
import math
import hashlib
from typing import List


class LocalEmbedder:
    """Generates normalized 64-dimensional float embeddings locally without calling any cloud API.

    Uses a deterministic feature hashing projection matching nomic-embed-text dimensionality.
    """

    DIMENSIONS = 64

    @classmethod
    def embed_text(cls, text: str) -> List[float]:
        vec = [0.0] * cls.DIMENSIONS
        tokens = text.lower().split()
        if not tokens:
            return vec

        for token in tokens:
            # Hash token to obtain deterministic dimension slot
            token_hash = int(hashlib.md5(token.encode("utf-8")).hexdigest()[:8], 16)
            slot = token_hash % cls.DIMENSIONS
            sign = 1.0 if (token_hash & 1) else -1.0
            vec[slot] += sign * (1.0 + len(token) * 0.1)

        # L2 Normalization
        norm = math.sqrt(sum(x * x for x in vec))
        if norm > 0.0:
            vec = [round(x / norm, 6) for x in vec]

        return vec
