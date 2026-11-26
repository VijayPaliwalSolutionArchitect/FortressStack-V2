"""app/routes/documents.py — Sovereign RAG document ingestion & semantic search endpoints."""

from __future__ import annotations
import hashlib
from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, Field

from ..database.document_repository import DocumentRepository
from ..rag.parser import DocumentParser
from ..rag.chunker import SemanticChunker
from ..rag.local_embedder import LocalEmbedder
from ..rag.search import SovereignVectorSearch
from ..dlp.classification_scanner import ClassificationScanner

router = APIRouter(prefix="/api/v1/documents", tags=["documents"])


class IngestDocumentRequest(BaseModel):
    team_id: str
    title: str = Field(..., min_length=2)
    filename: str = Field(..., min_length=3)
    content: str = Field(..., min_length=10)
    classification_level: Optional[str] = "UNCLASSIFIED"


class SearchRequest(BaseModel):
    team_id: str
    query: str = Field(..., min_length=2)
    top_k: Optional[int] = 3
    min_similarity: Optional[float] = 0.25


def get_doc_repo(request: Request) -> DocumentRepository:
    return request.app.state.doc_repo


@router.post("/ingest")
def ingest_document(req: IngestDocumentRequest, doc_repo: DocumentRepository = Depends(get_doc_repo)):
    # 1. Parse & validate text
    parsed = DocumentParser.parse_text(req.content, req.filename)

    # 2. Scan classification
    scanned = ClassificationScanner.scan(req.content)
    classification_level = req.classification_level or scanned["classification_level"]

    # 3. Semantic Chunking
    chunker = SemanticChunker(target_chunk_tokens=512, overlap_tokens=64)
    raw_chunks = chunker.chunk_document(parsed["clean_content"])

    # 4. Generate Local Embeddings
    embedded_chunks = []
    for c in raw_chunks:
        emb = LocalEmbedder.embed_text(c["content"])
        embedded_chunks.append({
            "content": c["content"],
            "embedding": emb,
            "token_count": c["token_count"],
        })

    # 5. Store document record & chunks
    sha256_hash = hashlib.sha256(req.content.encode("utf-8")).hexdigest()
    doc_id = doc_repo.create_document(
        team_id=req.team_id,
        title=req.title,
        filename=req.filename,
        classification_level=classification_level,
        file_size_bytes=len(req.content),
        sha256_hash=sha256_hash,
    )
    doc_repo.add_chunks(doc_id, req.team_id, embedded_chunks)

    return {
        "document_id": doc_id,
        "title": req.title,
        "classification_level": classification_level,
        "total_chunks": len(embedded_chunks),
        "sha256_hash": sha256_hash,
        "status": "INGESTED_SOVEREIGN",
    }


@router.get("")
def list_documents(team_id: Optional[str] = None, doc_repo: DocumentRepository = Depends(get_doc_repo)):
    return doc_repo.list_documents(team_id=team_id)


@router.post("/search")
def search_documents(req: SearchRequest, doc_repo: DocumentRepository = Depends(get_doc_repo)):
    searcher = SovereignVectorSearch(doc_repo)
    results = searcher.search(
        team_id=req.team_id,
        query=req.query,
        top_k=req.top_k or 3,
        min_similarity=req.min_similarity or 0.25,
    )
    return {
        "query": req.query,
        "team_id": req.team_id,
        "matches_found": len(results),
        "results": results,
    }
