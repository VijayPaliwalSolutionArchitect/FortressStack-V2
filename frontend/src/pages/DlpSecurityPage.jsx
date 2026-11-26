import React, { useState } from 'react';
import axios from 'axios';

export default function DlpSecurityPage() {
  const [testText, setTestText] = useState(
    'TOP SECRET // NOFORN Defense briefing: Officer SSN is 000-12-3456 and AWS secret is AKIAIOSFODNN7EXAMPLE.'
  );
  const [scanResult, setScanResult] = useState(null);
  const [scanning, setScanning] = useState(false);

  // Watermark state
  const [wmTitle, setWmTitle] = useState('Tactical Fleet Architecture');
  const [wmResult, setWmResult] = useState(null);

  const handleScan = async () => {
    setScanning(true);
    try {
      const res = await axios.post('/api/v1/dlp/scan', { text: testText });
      setScanResult(res.data);
    } catch (err) {
      alert('Scan failed: ' + (err.response?.data?.detail || err.message));
    } finally {
      setScanning(false);
    }
  };

  const handleWatermark = async () => {
    try {
      const res = await axios.post('/api/v1/dlp/export-watermark', {
        team_id: 'team-defense-01',
        actor: 'chief-sre@defense.internal',
        document_title: wmTitle,
      });
      setWmResult(res.data);
    } catch (err) {
      alert('Watermark failed: ' + (err.response?.data?.detail || err.message));
    }
  };

  return (
    <div style={{ padding: '0 24px 32px 24px' }}>
      <div style={{ marginBottom: '20px' }}>
        <h2 style={{ fontSize: '20px', fontWeight: 700, color: '#fff' }}>🛡️ Data Loss Prevention (DLP) & Export Watermarker</h2>
        <p style={{ fontSize: '13px', color: '#94a3b8' }}>
          Pre-inference credential sanitization and cryptographic tamper-evident export watermarking
        </p>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '20px' }}>
        {/* DLP Scanner Tester */}
        <div className="glass-panel" style={{ padding: '20px' }}>
          <h3 style={{ fontSize: '16px', fontWeight: 700, color: '#fff', marginBottom: '8px' }}>
            Interactive Classification & PII Sanitizer
          </h3>
          <p style={{ fontSize: '12px', color: '#94a3b8', marginBottom: '14px' }}>
            Paste sensitive text containing defense markings, SSNs, Aadhaar, PAN, or API keys:
          </p>

          <textarea
            className="glass-input"
            rows={5}
            style={{ width: '100%', fontSize: '12px', marginBottom: '10px', resize: 'vertical' }}
            value={testText}
            onChange={(e) => setTestText(e.target.value)}
          />

          <button className="btn-primary" onClick={handleScan} disabled={scanning}>
            {scanning ? 'Scanning...' : 'Scan & Sanitize Prompt'}
          </button>

          {scanResult && (
            <div style={{ marginTop: '16px', display: 'flex', flexDirection: 'column', gap: '10px' }}>
              <div style={{ display: 'flex', gap: '8px', alignItems: 'center' }}>
                <span style={{ fontSize: '12px', color: '#94a3b8' }}>Classification:</span>
                <span className={`badge ${
                  scanResult.classification.classification_level === 'TOP_SECRET' ? 'badge-topsecret' :
                  scanResult.classification.classification_level === 'SECRET' ? 'badge-secret' : 'badge-confidential'
                }`}>
                  {scanResult.classification.classification_level}
                </span>
                <span className="badge badge-airgap">AIR-GAP MANDATED</span>
              </div>

              <div>
                <span style={{ fontSize: '11px', color: '#94a3b8' }}>Redacted Tokens:</span>
                <div style={{ display: 'flex', gap: '6px', flexWrap: 'wrap', marginTop: '4px' }}>
                  {scanResult.redacted_items.length === 0 ? (
                    <span style={{ fontSize: '11px', color: '#64748b' }}>None detected</span>
                  ) : (
                    scanResult.redacted_items.map((item, idx) => (
                      <span key={idx} className="badge" style={{ background: 'rgba(244,63,94,0.2)', color: '#fb7185' }}>
                        {item}
                      </span>
                    ))
                  )}
                </div>
              </div>

              <div>
                <span style={{ fontSize: '11px', color: '#94a3b8' }}>Sanitized Output (Safe for Weights):</span>
                <div style={{
                  background: 'rgba(0,0,0,0.4)',
                  padding: '10px',
                  borderRadius: '6px',
                  fontSize: '11px',
                  fontFamily: 'monospace',
                  color: '#34d399',
                  marginTop: '4px'
                }}>
                  {scanResult.sanitized_text}
                </div>
              </div>
            </div>
          )}
        </div>

        {/* Cryptographic Export Watermarker */}
        <div className="glass-panel" style={{ padding: '20px' }}>
          <h3 style={{ fontSize: '16px', fontWeight: 700, color: '#fff', marginBottom: '8px' }}>
            Tamper-Evident Export Watermarking
          </h3>
          <p style={{ fontSize: '12px', color: '#94a3b8', marginBottom: '14px' }}>
            Generates verifiable SHA-256 integrity seals for air-gapped document dissemination:
          </p>

          <div style={{ display: 'flex', flexDirection: 'column', gap: '10px', marginBottom: '12px' }}>
            <div>
              <label style={{ fontSize: '11px', color: '#94a3b8', display: 'block', marginBottom: '4px' }}>Export Document Title</label>
              <input
                className="glass-input"
                style={{ width: '100%', fontSize: '12px' }}
                value={wmTitle}
                onChange={(e) => setWmTitle(e.target.value)}
              />
            </div>
            <button className="btn-secondary" onClick={handleWatermark}>
              Generate Export Compliance Seal
            </button>
          </div>

          {wmResult && (
            <div style={{
              background: '#040711',
              border: '1px solid rgba(16,185,129,0.3)',
              borderRadius: '8px',
              padding: '14px',
              fontFamily: 'monospace',
              fontSize: '11px',
              color: '#34d399',
              whiteSpace: 'pre-wrap'
            }}>
              {wmResult.header_banner}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
