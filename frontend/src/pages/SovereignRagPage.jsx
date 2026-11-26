import React, { useState, useEffect } from 'react';
import axios from 'axios';

export default function SovereignRagPage() {
  const [documents, setDocuments] = useState([]);
  const [title, setTitle] = useState('');
  const [filename, setFilename] = useState('');
  const [content, setContent] = useState('');
  const [classification, setClassification] = useState('UNCLASSIFIED');
  const [ingesting, setIngesting] = useState(false);

  // Search state
  const [searchQuery, setSearchQuery] = useState('');
  const [searchResults, setSearchResults] = useState([]);
  const [searching, setSearching] = useState(false);

  const fetchDocs = async () => {
    try {
      const res = await axios.get('/api/v1/documents');
      setDocuments(res.data);
    } catch (err) {
      console.error('Failed to fetch documents:', err);
    }
  };

  useEffect(() => {
    fetchDocs();
  }, []);

  const handleIngest = async (e) => {
    e.preventDefault();
    if (!content.trim() || ingesting) return;
    setIngesting(true);
    try {
      await axios.post('/api/v1/documents/ingest', {
        team_id: 'team-defense-01',
        title,
        filename: filename || `${title.toLowerCase().replace(/\s+/g, '_')}.md`,
        content,
        classification_level: classification,
      });
      setTitle('');
      setFilename('');
      setContent('');
      fetchDocs();
      alert('Document ingested into sovereign vector vault successfully.');
    } catch (err) {
      alert('Ingestion failed: ' + (err.response?.data?.detail || err.message));
    } finally {
      setIngesting(false);
    }
  };

  const handleSearch = async (e) => {
    e.preventDefault();
    if (!searchQuery.trim() || searching) return;
    setSearching(true);
    try {
      const res = await axios.post('/api/v1/documents/search', {
        team_id: 'team-defense-01',
        query: searchQuery,
        top_k: 4,
      });
      setSearchResults(res.data.results || []);
    } catch (err) {
      alert('Search failed: ' + (err.response?.data?.detail || err.message));
    } finally {
      setSearching(false);
    }
  };

  return (
    <div style={{ padding: '0 24px 32px 24px' }}>
      <div style={{ marginBottom: '20px' }}>
        <h2 style={{ fontSize: '20px', fontWeight: 700, color: '#fff' }}>📚 Sovereign RAG Document Vault</h2>
        <p style={{ fontSize: '13px', color: '#94a3b8' }}>
          Air-gapped document ingestion, 512-token semantic chunking, and local vector retrieval with zero cloud egress
        </p>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '20px' }}>
        {/* Document Ingestion Form */}
        <div className="glass-panel" style={{ padding: '20px' }}>
          <h3 style={{ fontSize: '16px', fontWeight: 700, color: '#fff', marginBottom: '12px' }}>
            + Ingest Sovereign Document
          </h3>
          <form onSubmit={handleIngest} style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
            <div>
              <label style={{ fontSize: '11px', color: '#94a3b8', display: 'block', marginBottom: '4px' }}>Document Title</label>
              <input
                className="glass-input"
                style={{ width: '100%', fontSize: '12px' }}
                placeholder="e.g. Hypersonic Scramjet Propulsion Specification"
                value={title}
                onChange={(e) => setTitle(e.target.value)}
                required
              />
            </div>

            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '10px' }}>
              <div>
                <label style={{ fontSize: '11px', color: '#94a3b8', display: 'block', marginBottom: '4px' }}>Filename</label>
                <input
                  className="glass-input"
                  style={{ width: '100%', fontSize: '12px' }}
                  placeholder="scramjet_propulsion.md"
                  value={filename}
                  onChange={(e) => setFilename(e.target.value)}
                />
              </div>
              <div>
                <label style={{ fontSize: '11px', color: '#94a3b8', display: 'block', marginBottom: '4px' }}>Classification</label>
                <select
                  className="glass-input"
                  style={{ width: '100%', fontSize: '12px' }}
                  value={classification}
                  onChange={(e) => setClassification(e.target.value)}
                >
                  <option value="UNCLASSIFIED">UNCLASSIFIED</option>
                  <option value="CONFIDENTIAL">CONFIDENTIAL</option>
                  <option value="SECRET">SECRET (ITAR)</option>
                  <option value="TOP_SECRET">TOP SECRET (NOFORN)</option>
                </select>
              </div>
            </div>

            <div>
              <label style={{ fontSize: '11px', color: '#94a3b8', display: 'block', marginBottom: '4px' }}>Document Body (Markdown / Text)</label>
              <textarea
                className="glass-input"
                rows={6}
                style={{ width: '100%', fontSize: '12px', resize: 'vertical' }}
                placeholder="Paste technical documentation, flight telemetry, or operational checklists..."
                value={content}
                onChange={(e) => setContent(e.target.value)}
                required
              />
            </div>

            <button type="submit" className="btn-primary" disabled={ingesting}>
              {ingesting ? 'Parsing & Chunking...' : 'Ingest & Compute Local Embeddings'}
            </button>
          </form>
        </div>

        {/* Semantic Search & Vector Inspection */}
        <div className="glass-panel" style={{ padding: '20px' }}>
          <h3 style={{ fontSize: '16px', fontWeight: 700, color: '#fff', marginBottom: '12px' }}>
            Local Vector Semantic Search
          </h3>
          <form onSubmit={handleSearch} style={{ display: 'flex', gap: '8px', marginBottom: '16px' }}>
            <input
              className="glass-input"
              style={{ flex: 1, fontSize: '12px' }}
              placeholder="Query vault (e.g. liquid oxygen cryogenic propulsion)..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
            />
            <button type="submit" className="btn-primary" disabled={searching}>
              {searching ? 'Searching...' : 'Search'}
            </button>
          </form>

          {/* Search Results */}
          <div style={{ display: 'flex', flexDirection: 'column', gap: '10px', maxHeight: '360px', overflowY: 'auto' }}>
            {searchResults.length === 0 ? (
              <div style={{ textAlign: 'center', padding: '32px', color: '#64748b', fontSize: '12px' }}>
                Run a vector query to inspect matched chunks and cosine similarity scores.
              </div>
            ) : (
              searchResults.map((r, idx) => (
                <div key={idx} className="glass-card" style={{ padding: '12px' }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '4px' }}>
                    <span style={{ fontSize: '13px', fontWeight: 700, color: '#fff' }}>{r.document_title}</span>
                    <span className="badge" style={{ background: 'rgba(16,185,129,0.2)', color: '#34d399' }}>
                      Cosine: {r.similarity}
                    </span>
                  </div>
                  <div style={{ fontSize: '11px', color: '#94a3b8', fontStyle: 'italic', marginBottom: '6px' }}>
                    "{r.content}"
                  </div>
                  <div style={{ fontSize: '10px', color: '#64748b', display: 'flex', justifyContent: 'space-between' }}>
                    <span>Chunk ID: {r.chunk_id}</span>
                    <span style={{ color: '#fbbf24' }}>{r.classification_level}</span>
                  </div>
                </div>
              ))
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
