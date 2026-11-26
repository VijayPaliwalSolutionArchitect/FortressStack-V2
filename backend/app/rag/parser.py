"""app/rag/parser.py — Plaintext, Markdown, and tabular local document parser."""

from __future__ import annotations
import re
from typing import Dict, Any


class DocumentParser:
    """Parses raw text, markdown, and structured records into normalized clean lines."""

    @classmethod
    def parse_text(cls, raw_content: str, filename: str) -> Dict[str, Any]:
        # Strip excessive null characters or trailing whitespace
        cleaned = raw_content.replace("\x00", "").strip()

        # Count lines and approximate token count (avg 4 chars/token)
        lines = cleaned.splitlines()
        approx_tokens = max(1, len(cleaned) // 4)

        return {
            "filename": filename,
            "raw_length": len(raw_content),
            "clean_content": cleaned,
            "line_count": len(lines),
            "approx_tokens": approx_tokens,
        }
