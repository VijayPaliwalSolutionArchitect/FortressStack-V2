import React from 'react';

export default function Navbar({ activeTab, setActiveTab, stats }) {
  const tabs = [
    { id: 'perimeter', label: '🛰️ Air-Gap Radar' },
    { id: 'models', label: '🧠 Sovereign Models & Chat' },
    { id: 'teams', label: '👥 Teams & Quotas' },
    { id: 'vault', label: '📚 Sovereign Document Vault' },
    { id: 'dlp', label: '🛡️ DLP & Classification' },
    { id: 'audit', label: '📜 Cryptographic Audit' },
  ];

  return (
    <header className="glass-panel" style={{ margin: '16px 24px', padding: '14px 24px' }}>
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: '16px' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '14px' }}>
          <div style={{
            width: '42px',
            height: '42px',
            borderRadius: '10px',
            background: 'linear-gradient(135deg, #10b981, #0284c7)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            fontWeight: 800,
            fontSize: '22px',
            color: '#fff',
            boxShadow: '0 0 20px rgba(16,185,129,0.45)'
          }}>
            FS
          </div>
          <div>
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
              <h1 style={{ fontSize: '18px', fontWeight: 700, letterSpacing: '-0.02em', color: '#fff' }}>FortressStack V2</h1>
              <span className="badge badge-airgap" style={{ fontSize: '10px' }}>AIR-GAP ACTIVE</span>
              <span style={{ fontSize: '11px', color: '#64748b', fontWeight: 500 }}>Zero Cloud Egress</span>
            </div>
            <p style={{ fontSize: '12px', color: '#94a3b8' }}>Sovereign On-Prem AI Gateway & Reasoning Appliance</p>
          </div>
        </div>

        {/* Navigation Tabs */}
        <nav style={{ display: 'flex', gap: '6px', flexWrap: 'wrap' }}>
          {tabs.map((tab) => {
            const isActive = activeTab === tab.id;
            return (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id)}
                style={{
                  display: 'flex',
                  alignItems: 'center',
                  gap: '6px',
                  padding: '7px 12px',
                  borderRadius: '8px',
                  fontSize: '12px',
                  fontWeight: 600,
                  cursor: 'pointer',
                  border: isActive ? '1px solid rgba(16, 185, 129, 0.5)' : '1px solid transparent',
                  background: isActive ? 'rgba(16, 185, 129, 0.14)' : 'transparent',
                  color: isActive ? '#34d399' : '#94a3b8',
                  transition: 'all 0.15s ease'
                }}
              >
                <span>{tab.label}</span>
              </button>
            );
          })}
        </nav>

        {/* Status Indicators */}
        <div style={{ display: 'flex', alignItems: 'center', gap: '16px', fontSize: '12px' }}>
          <div style={{ textAlign: 'right' }}>
            <div style={{ color: '#64748b' }}>Hardware Profile</div>
            <div style={{ fontWeight: 700, color: '#38bdf8' }}>RTX 6000 Ada (48GB)</div>
          </div>
          <div style={{ height: '24px', width: '1px', background: 'rgba(255,255,255,0.1)' }}></div>
          <div style={{ textAlign: 'right' }}>
            <div style={{ color: '#64748b' }}>Appliance Port</div>
            <div style={{ fontWeight: 700, color: '#10b981' }}>:8096</div>
          </div>
        </div>
      </div>
    </header>
  );
}
