import React, { useState, useEffect } from 'react';
import axios from 'axios';

export default function AuditCompliancePage() {
  const [logs, setLogs] = useState([]);
  const [chainStatus, setChainStatus] = useState(null);
  const [loading, setLoading] = useState(true);

  const fetchData = async () => {
    try {
      setLoading(true);
      const [logRes, chainRes] = await Promise.all([
        axios.get('/api/v1/audit/logs?limit=40'),
        axios.get('/api/v1/audit/verify'),
      ]);
      setLogs(logRes.data);
      setChainStatus(chainRes.data);
    } catch (err) {
      console.error('Failed to fetch audit data:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, []);

  return (
    <div style={{ padding: '0 24px 32px 24px' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '20px', flexWrap: 'wrap', gap: '12px' }}>
        <div>
          <h2 style={{ fontSize: '20px', fontWeight: 700, color: '#fff' }}>📜 Cryptographic Audit Ledger & Chain Integrity</h2>
          <p style={{ fontSize: '13px', color: '#94a3b8' }}>
            Append-only compliance log where every event is cryptographically hashed to the preceding record (SHA-256)
          </p>
        </div>

        {chainStatus && (
          <div style={{
            display: 'flex',
            alignItems: 'center',
            gap: '10px',
            background: chainStatus.verified ? 'rgba(16, 185, 129, 0.15)' : 'rgba(244, 63, 94, 0.15)',
            border: chainStatus.verified ? '1px solid rgba(16, 185, 129, 0.4)' : '1px solid rgba(244, 63, 94, 0.4)',
            padding: '8px 16px',
            borderRadius: '8px'
          }}>
            <span style={{ fontSize: '16px' }}>{chainStatus.verified ? '🔒' : '⚠️'}</span>
            <div>
              <div style={{ fontSize: '12px', fontWeight: 700, color: chainStatus.verified ? '#34d399' : '#fb7185' }}>
                {chainStatus.verified ? 'CHAIN INTEGRITY INTACT' : 'TAMPER DETECTED'}
              </div>
              <div style={{ fontSize: '10px', color: '#94a3b8' }}>
                {chainStatus.total_records} Records Continuous • Zero Fork
              </div>
            </div>
          </div>
        )}
      </div>

      {/* Logs Table */}
      <div className="glass-panel" style={{ padding: '20px' }}>
        <h3 style={{ fontSize: '15px', fontWeight: 700, color: '#fff', marginBottom: '14px' }}>
          Recent Air-Gap Audit Events
        </h3>

        {loading ? (
          <div style={{ color: '#94a3b8', fontSize: '12px' }}>Loading cryptographic ledger...</div>
        ) : (
          <div style={{ overflowX: 'auto' }}>
            <table style={{ width: '100%', fontSize: '11px', textAlign: 'left', borderCollapse: 'collapse' }}>
              <thead>
                <tr style={{ borderBottom: '1px solid rgba(255,255,255,0.1)', color: '#64748b' }}>
                  <th style={{ padding: '8px' }}>Timestamp</th>
                  <th style={{ padding: '8px' }}>Actor</th>
                  <th style={{ padding: '8px' }}>Action</th>
                  <th style={{ padding: '8px' }}>Destination</th>
                  <th style={{ padding: '8px' }}>Status</th>
                  <th style={{ padding: '8px' }}>Cryptographic Hash (SHA256)</th>
                </tr>
              </thead>
              <tbody>
                {logs.map((log) => (
                  <tr key={log.id} style={{ borderBottom: '1px solid rgba(255,255,255,0.04)' }}>
                    <td style={{ padding: '8px', fontFamily: 'monospace', color: '#94a3b8' }}>
                      {new Date(log.timestamp).toLocaleTimeString()}
                    </td>
                    <td style={{ padding: '8px', color: '#cbd5e1', fontWeight: 600 }}>{log.actor}</td>
                    <td style={{ padding: '8px' }}>
                      <span className="badge" style={{ background: 'rgba(59,130,246,0.15)', color: '#60a5fa' }}>
                        {log.action}
                      </span>
                    </td>
                    <td style={{ padding: '8px', fontFamily: 'monospace', color: '#94a3b8' }}>
                      {log.egress_destination || 'localhost:11434'}
                    </td>
                    <td style={{ padding: '8px' }}>
                      <span className={`badge ${log.status === 'ALLOWED' ? 'badge-airgap' : 'badge-topsecret'}`}>
                        {log.status}
                      </span>
                    </td>
                    <td style={{ padding: '8px', fontFamily: 'monospace', color: '#38bdf8', fontSize: '10px' }}>
                      {log.row_hash?.substring(0, 20)}...
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}
