"""app/rag/chunker.py — Deterministic semantic sliding window chunker (512 tokens / 64 overlap)."""

from __future__ import annotations
from typing import List, Dict, Any


class SemanticChunker:
    """Splits documents into fixed-size overlapping chunks respecting paragraph boundaries."""

    def __init__(self, target_chunk_tokens: int = 512, overlap_tokens: int = 64):
        self.target_tokens = target_chunk_tokens
        self.overlap = overlap_tokens

    def chunk_document(self, text: str) -> List[Dict[str, Any]]:
        paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
        if not paragraphs:
            paragraphs = [text.strip()] if text.strip() else []

        chunks: List[Dict[str, Any]] = []
        current_chunk_words: List[str] = []
        current_token_count = 0

        for para in paragraphs:
            words = para.split()
            para_tokens = max(1, len(words) * 4 // 3)  # approx tokens

            if current_token_count + para_tokens > self.target_tokens and current_chunk_words:
                content = " ".join(current_chunk_words)
                chunks.append({
                    "content": content,
                    "token_count": current_token_count,
                })
                # Retain overlap words
                overlap_word_count = max(1, self.overlap * 3 // 4)
                current_chunk_words = current_chunk_words[-overlap_word_count:]
                current_token_count = len(current_chunk_words) * 4 // 3

            current_chunk_words.extend(words)
            current_token_count += para_tokens

        if current_chunk_words:
            content = " ".join(current_chunk_words)
            chunks.append({
                "content": content,
                "token_count": current_token_count,
            })

        return chunks
