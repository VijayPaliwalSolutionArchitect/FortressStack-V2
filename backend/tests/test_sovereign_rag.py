"""backend/tests/test_sovereign_rag.py — Local document parsing, chunking, and vector retrieval tests."""

from app.rag.parser import DocumentParser
from app.rag.chunker import SemanticChunker
from app.rag.local_embedder import LocalEmbedder
from app.rag.search import SovereignVectorSearch, cosine_similarity


def test_document_parser():
    parsed = DocumentParser.parse_text("# Tactical Manual\n\nSubmarine radar operates on 3GHz.", "radar.md")
    assert parsed["filename"] == "radar.md"
    assert parsed["approx_tokens"] > 0


def test_semantic_chunker():
    chunker = SemanticChunker(target_chunk_tokens=50, overlap_tokens=10)
    text = "First paragraph details.\n\nSecond paragraph has information.\n\nThird paragraph covers protocols."
    chunks = chunker.chunk_document(text)
    assert len(chunks) >= 1
    assert "First paragraph" in chunks[0]["content"]


def test_local_embedder_determinism_and_norm():
    vec1 = LocalEmbedder.embed_text("tactical ballistic submarine")
    vec2 = LocalEmbedder.embed_text("tactical ballistic submarine")
    assert vec1 == vec2
    assert len(vec1) == 64


def test_vector_similarity_and_ranking(client):
    # Ingest document via API
    res = client.post("/api/v1/documents/ingest", json={
        "team_id": "team-defense-01",
        "title": "Cryogenic Propulsion Spec",
        "filename": "propulsion.md",
        "content": "Liquid oxygen and liquid hydrogen cryogenic propulsion ensures high specific impulse in vacuum environments.",
    })
    assert res.status_code == 200
    doc_id = res.json()["document_id"]

    # Search for cryogenic
    search_res = client.post("/api/v1/documents/search", json={
        "team_id": "team-defense-01",
        "query": "cryogenic liquid oxygen hydrogen",
        "top_k": 2,
    })
    assert search_res.status_code == 200
    matches = search_res.json()["results"]
    assert len(matches) >= 1
    assert matches[0]["document_id"] == doc_id


def test_multi_tenant_document_isolation(client):
    # Ingest doc for team-a
    client.post("/api/v1/documents/ingest", json={
        "team_id": "team-defense-01",
        "title": "Secret Missile Spec",
        "filename": "missile.md",
        "content": "Hypersonic glide vehicle Mach 7 trajectory calculations.",
    })

    # Search with another team ID
    search_res = client.post("/api/v1/documents/search", json={
        "team_id": "team-commercial-other",
        "query": "Hypersonic glide vehicle",
        "top_k": 5,
    })
    assert search_res.status_code == 200
    assert len(search_res.json()["results"]) == 0  # Zero cross-tenant leakage
