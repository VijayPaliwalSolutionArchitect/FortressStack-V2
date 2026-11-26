"""app/rag/search.py — Cosine similarity vector search over sovereign document chunks."""

from __future__ import annotations
import math
from typing import List, Dict, Any
from .local_embedder import LocalEmbedder
from ..database.document_repository import DocumentRepository


def cosine_similarity(v1: List[float], v2: List[float]) -> float:
    if not v1 or not v2 or len(v1) != len(v2):
        return 0.0
    dot = sum(a * b for a, b in zip(v1, v2))
    return max(0.0, min(1.0, dot))


class SovereignVectorSearch:
    """Performs localized top-k semantic retrieval strictly restricted to the caller's team."""

    def __init__(self, doc_repo: DocumentRepository):
        self.doc_repo = doc_repo

    def search(self, team_id: str, query: str, top_k: int = 3, min_similarity: float = 0.25) -> List[Dict[str, Any]]:
        query_vec = LocalEmbedder.embed_text(query)
        chunks = self.doc_repo.get_chunks_for_team(team_id)

        scored: List[Dict[str, Any]] = []
        for c in chunks:
            sim = cosine_similarity(query_vec, c.get("embedding", []))
            if sim >= min_similarity:
                scored.append({
                    "chunk_id": c["id"],
                    "document_id": c["document_id"],
                    "document_title": c.get("document_title", "Unknown"),
                    "classification_level": c.get("classification_level", "UNCLASSIFIED"),
                    "content": c["content"],
                    "similarity": round(sim, 4),
                })

        scored.sort(key=lambda x: x["similarity"], reverse=True)
        return scored[:top_k]
