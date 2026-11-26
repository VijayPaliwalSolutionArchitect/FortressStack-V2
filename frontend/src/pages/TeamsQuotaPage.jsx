import React, { useState, useEffect } from 'react';
import axios from 'axios';

export default function TeamsQuotaPage() {
  const [teams, setTeams] = useState([]);
  const [loading, setLoading] = useState(true);

  // New Team Modal State
  const [showTeamModal, setShowTeamModal] = useState(false);
  const [teamName, setTeamName] = useState('');
  const [teamDesc, setTeamDesc] = useState('');
  const [monthlyQuota, setMonthlyQuota] = useState(10000000);
  const [rateLimitRpm, setRateLimitRpm] = useState(120);

  // New Key Modal State
  const [selectedTeam, setSelectedTeam] = useState(null);
  const [keyLabel, setKeyLabel] = useState('Worker Key');
  const [keyRole, setKeyRole] = useState('DEVELOPER');
  const [createdKey, setCreatedKey] = useState(null);

  const fetchTeams = async () => {
    try {
      setLoading(true);
      const res = await axios.get('/api/v1/teams');
      setTeams(res.data);
    } catch (err) {
      console.error('Failed to fetch teams:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchTeams();
  }, []);

  const handleCreateTeam = async (e) => {
    e.preventDefault();
    try {
      await axios.post('/api/v1/teams', {
        name: teamName,
        description: teamDesc,
        monthly_quota: parseInt(monthlyQuota),
        rate_limit_rpm: parseInt(rateLimitRpm),
      });
      setShowTeamModal(false);
      setTeamName('');
      setTeamDesc('');
      fetchTeams();
    } catch (err) {
      alert('Failed to create team: ' + (err.response?.data?.detail || err.message));
    }
  };

  const handleCreateKey = async (e) => {
    e.preventDefault();
    if (!selectedTeam) return;
    try {
      const res = await axios.post(`/api/v1/teams/${selectedTeam.id}/keys`, {
        label: keyLabel,
        role: keyRole,
        rate_limit_rpm: 60,
      });
      setCreatedKey(res.data);
    } catch (err) {
      alert('Failed to generate key: ' + (err.response?.data?.detail || err.message));
    }
  };

  return (
    <div style={{ padding: '0 24px 32px 24px' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '20px', flexWrap: 'wrap', gap: '12px' }}>
        <div>
          <h2 style={{ fontSize: '20px', fontWeight: 700, color: '#fff' }}>👥 Multi-Tenant Teams & Quota Budgets</h2>
          <p style={{ fontSize: '13px', color: '#94a3b8' }}>
            Allocate monthly token quotas, enforce token-bucket rate limits, and issue scoped Bearer keys
          </p>
        </div>
        <button className="btn-primary" onClick={() => setShowTeamModal(true)}>
          + Add New Team
        </button>
      </div>

      {/* Teams Grid */}
      <div style={{ display: 'flex', flexDirection: 'column', gap: '14px' }}>
        {teams.map((t) => {
          const usedPct = Math.min(100, (t.tokens_used_this_month / t.monthly_token_quota) * 100);
          return (
            <div key={t.id} className="glass-card" style={{ padding: '20px' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', flexWrap: 'wrap', gap: '12px', marginBottom: '14px' }}>
                <div>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                    <h3 style={{ fontSize: '16px', fontWeight: 700, color: '#fff' }}>{t.name}</h3>
                    <span className="badge badge-airgap">ACTIVE</span>
                    <span style={{ fontSize: '11px', fontFamily: 'monospace', color: '#64748b' }}>{t.id}</span>
                  </div>
                  <p style={{ fontSize: '12px', color: '#94a3b8', marginTop: '4px' }}>{t.description || 'No description provided'}</p>
                </div>

                <div style={{ display: 'flex', gap: '10px' }}>
                  <button
                    className="btn-secondary"
                    style={{ fontSize: '12px', padding: '6px 12px' }}
                    onClick={() => {
                      setSelectedTeam(t);
                      setCreatedKey(null);
                    }}
                  >
                    + Generate API Key
                  </button>
                </div>
              </div>

              {/* Quota Progress Bar */}
              <div>
                <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '12px', marginBottom: '6px' }}>
                  <span style={{ color: '#94a3b8' }}>
                    Token Consumption: <strong style={{ color: '#fff' }}>{t.tokens_used_this_month.toLocaleString()}</strong> / {t.monthly_token_quota.toLocaleString()} tokens
                  </span>
                  <span style={{ fontWeight: 700, color: usedPct > 85 ? '#f43f5e' : '#34d399' }}>
                    {usedPct.toFixed(1)}% Used
                  </span>
                </div>
                <div style={{ height: '8px', background: 'rgba(255,255,255,0.06)', borderRadius: '4px', overflow: 'hidden' }}>
                  <div style={{
                    height: '100%',
                    width: `${usedPct}%`,
                    background: usedPct > 85 ? 'linear-gradient(90deg, #f59e0b, #ef4444)' : 'linear-gradient(90deg, #10b981, #06b6d4)',
                    borderRadius: '4px'
                  }}></div>
                </div>
              </div>
            </div>
          );
        })}
      </div>

      {/* New Team Modal */}
      {showTeamModal && (
        <div style={{
          position: 'fixed',
          top: 0,
          left: 0,
          right: 0,
          bottom: 0,
          background: 'rgba(0,0,0,0.8)',
          backdropFilter: 'blur(8px)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          zIndex: 100,
          padding: '16px'
        }}>
          <div className="glass-panel" style={{ width: '100%', maxWidth: '480px', padding: '24px' }}>
            <h3 style={{ fontSize: '18px', fontWeight: 700, marginBottom: '6px' }}>Add Multi-Tenant Team</h3>
            <p style={{ fontSize: '12px', color: '#94a3b8', marginBottom: '16px' }}>
              Create an isolated tenant with dedicated token budget and rate limit caps.
            </p>
            <form onSubmit={handleCreateTeam} style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
              <div>
                <label style={{ fontSize: '12px', color: '#94a3b8', display: 'block', marginBottom: '4px' }}>Team Name</label>
                <input
                  className="glass-input"
                  style={{ width: '100%' }}
                  placeholder="e.g. Avionics Guidance Division"
                  value={teamName}
                  onChange={(e) => setTeamName(e.target.value)}
                  required
                />
              </div>
              <div>
                <label style={{ fontSize: '12px', color: '#94a3b8', display: 'block', marginBottom: '4px' }}>Description</label>
                <input
                  className="glass-input"
                  style={{ width: '100%' }}
                  placeholder="Purpose and clearance of this group..."
                  value={teamDesc}
                  onChange={(e) => setTeamDesc(e.target.value)}
                />
              </div>
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '10px' }}>
                <div>
                  <label style={{ fontSize: '12px', color: '#94a3b8', display: 'block', marginBottom: '4px' }}>Monthly Quota (Tokens)</label>
                  <input
                    type="number"
                    className="glass-input"
                    style={{ width: '100%' }}
                    value={monthlyQuota}
                    onChange={(e) => setMonthlyQuota(e.target.value)}
                  />
                </div>
                <div>
                  <label style={{ fontSize: '12px', color: '#94a3b8', display: 'block', marginBottom: '4px' }}>Rate Limit (RPM)</label>
                  <input
                    type="number"
                    className="glass-input"
                    style={{ width: '100%' }}
                    value={rateLimitRpm}
                    onChange={(e) => setRateLimitRpm(e.target.value)}
                  />
                </div>
              </div>
              <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '10px', marginTop: '12px' }}>
                <button type="button" className="btn-secondary" onClick={() => setShowTeamModal(false)}>Cancel</button>
                <button type="submit" className="btn-primary">Create Team</button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Generate API Key Modal */}
      {selectedTeam && (
        <div style={{
          position: 'fixed',
          top: 0,
          left: 0,
          right: 0,
          bottom: 0,
          background: 'rgba(0,0,0,0.8)',
          backdropFilter: 'blur(8px)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          zIndex: 100,
          padding: '16px'
        }}>
          <div className="glass-panel" style={{ width: '100%', maxWidth: '520px', padding: '24px' }}>
            <h3 style={{ fontSize: '18px', fontWeight: 700, marginBottom: '4px' }}>Generate Scoped API Key</h3>
            <p style={{ fontSize: '12px', color: '#94a3b8', marginBottom: '16px' }}>
              Target Tenant: <strong>{selectedTeam.name}</strong>
            </p>

            {createdKey ? (
              <div>
                <div style={{
                  padding: '14px',
                  borderRadius: '8px',
                  background: 'rgba(16, 185, 129, 0.15)',
                  border: '1px solid rgba(16, 185, 129, 0.4)',
                  marginBottom: '14px'
                }}>
                  <div style={{ fontSize: '12px', color: '#34d399', fontWeight: 700, marginBottom: '6px' }}>
                    ✅ API Key Created (Copy it now, it will not be shown again):
                  </div>
                  <div style={{
                    fontFamily: 'monospace',
                    fontSize: '13px',
                    color: '#fff',
                    wordBreak: 'break-all',
                    background: 'rgba(0,0,0,0.4)',
                    padding: '8px',
                    borderRadius: '4px'
                  }}>
                    {createdKey.raw_token}
                  </div>
                </div>
                <div style={{ display: 'flex', justifyContent: 'flex-end' }}>
                  <button className="btn-secondary" onClick={() => setSelectedTeam(null)}>Close</button>
                </div>
              </div>
            ) : (
              <form onSubmit={handleCreateKey} style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
                <div>
                  <label style={{ fontSize: '12px', color: '#94a3b8', display: 'block', marginBottom: '4px' }}>Key Label</label>
                  <input
                    className="glass-input"
                    style={{ width: '100%' }}
                    placeholder="e.g. CI Autonomous Drone Worker"
                    value={keyLabel}
                    onChange={(e) => setKeyLabel(e.target.value)}
                    required
                  />
                </div>
                <div>
                  <label style={{ fontSize: '12px', color: '#94a3b8', display: 'block', marginBottom: '4px' }}>Role Clearance</label>
                  <select
                    className="glass-input"
                    style={{ width: '100%' }}
                    value={keyRole}
                    onChange={(e) => setKeyRole(e.target.value)}
                  >
                    <option value="DEVELOPER">DEVELOPER (Inference & RAG Search)</option>
                    <option value="COMPLIANCE_OFFICER">COMPLIANCE_OFFICER (Audit Access)</option>
                    <option value="ADMIN">ADMIN (Full Fleet Control)</option>
                  </select>
                </div>
                <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '10px', marginTop: '10px' }}>
                  <button type="button" className="btn-secondary" onClick={() => setSelectedTeam(null)}>Cancel</button>
                  <button type="submit" className="btn-primary">Generate Bearer Key</button>
                </div>
              </form>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
