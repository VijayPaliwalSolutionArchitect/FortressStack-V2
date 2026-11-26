"""app/database/document_repository.py — Sovereign RAG document & vector chunk repository."""

from __future__ import annotations
import json
import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from .connection import Database


class DocumentRepository:
    """Stores local document corpora and chunk embeddings with strict team isolation."""

    def __init__(self, db: Database):
        self.db = db

    def create_document(
        self,
        team_id: str,
        title: str,
        filename: str,
        classification_level: str = "UNCLASSIFIED",
        file_size_bytes: int = 0,
        sha256_hash: str = ""
    ) -> str:
        doc_id = f"doc-{uuid.uuid4().hex[:8]}"
        now = datetime.now(timezone.utc).isoformat()
        with self.db._conn:
            self.db.execute(
                """
                INSERT INTO documents (id, team_id, title, filename, classification_level, total_chunks, file_size_bytes, sha256_hash, created_at)
                VALUES (?, ?, ?, ?, ?, 0, ?, ?, ?)
                """,
                (doc_id, team_id, title, filename, classification_level, file_size_bytes, sha256_hash, now)
            )
        return doc_id

    def add_chunks(self, document_id: str, team_id: str, chunks: List[Dict[str, Any]]):
        now = datetime.now(timezone.utc).isoformat()
        with self.db._conn:
            for idx, c in enumerate(chunks):
                chunk_id = f"chk-{uuid.uuid4().hex[:8]}"
                embedding_json = json.dumps(c.get("embedding", []))
                self.db.execute(
                    """
                    INSERT INTO document_chunks (id, document_id, team_id, chunk_index, content, embedding_json, token_count, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (chunk_id, document_id, team_id, idx, c["content"], embedding_json, c.get("token_count", 0), now)
                )
            self.db.execute("UPDATE documents SET total_chunks = ? WHERE id = ?", (len(chunks), document_id))

    def list_documents(self, team_id: Optional[str] = None) -> List[Dict[str, Any]]:
        if team_id:
            cursor = self.db.execute("SELECT * FROM documents WHERE team_id = ? ORDER BY created_at DESC", (team_id,))
        else:
            cursor = self.db.execute("SELECT * FROM documents ORDER BY created_at DESC")
        return [dict(row) for row in cursor.fetchall()]

    def get_document(self, doc_id: str) -> Optional[Dict[str, Any]]:
        cursor = self.db.execute("SELECT * FROM documents WHERE id = ?", (doc_id,))
        row = cursor.fetchone()
        return dict(row) if row else None

    def get_chunks_for_team(self, team_id: str) -> List[Dict[str, Any]]:
        cursor = self.db.execute(
            """
            SELECT c.*, d.title as document_title, d.classification_level
            FROM document_chunks c
            JOIN documents d ON c.document_id = d.id
            WHERE c.team_id = ?
            ORDER BY c.chunk_index ASC
            """,
            (team_id,)
        )
        results = []
        for row in cursor.fetchall():
            item = dict(row)
            item["embedding"] = json.loads(item["embedding_json"])
            results.append(item)
        return results
