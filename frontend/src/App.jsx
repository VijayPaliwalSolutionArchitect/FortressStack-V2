import React, { useState, useEffect } from 'react';
import axios from 'axios';
import Navbar from './components/Navbar';
import AirgapPerimeterPage from './pages/AirgapPerimeterPage';
import ModelAppliancePage from './pages/ModelAppliancePage';
import TeamsQuotaPage from './pages/TeamsQuotaPage';
import SovereignRagPage from './pages/SovereignRagPage';
import DlpSecurityPage from './pages/DlpSecurityPage';
import AuditCompliancePage from './pages/AuditCompliancePage';

export default function App() {
  const [activeTab, setActiveTab] = useState('perimeter');
  const [stats, setStats] = useState(null);

  const fetchStats = async () => {
    try {
      const res = await axios.get('/api/v1/admin/stats');
      setStats(res.data);
    } catch (err) {
      console.error('Failed to fetch admin stats:', err);
    }
  };

  useEffect(() => {
    fetchStats();
    const interval = setInterval(fetchStats, 10000);
    return () => clearInterval(interval);
  }, []);

  return (
    <div style={{ minHeight: '100vh', display: 'flex', flexDirection: 'column' }}>
      <Navbar activeTab={activeTab} setActiveTab={setActiveTab} stats={stats} />

      <main style={{ flex: 1 }}>
        {activeTab === 'perimeter' && <AirgapPerimeterPage />}
        {activeTab === 'models' && <ModelAppliancePage />}
        {activeTab === 'teams' && <TeamsQuotaPage />}
        {activeTab === 'vault' && <SovereignRagPage />}
        {activeTab === 'dlp' && <DlpSecurityPage />}
        {activeTab === 'audit' && <AuditCompliancePage />}
      </main>

      <footer style={{
        padding: '16px 24px',
        borderTop: '1px solid rgba(255,255,255,0.06)',
        display: 'flex',
        justifyContent: 'space-between',
        fontSize: '11px',
        color: '#64748b'
      }}>
        <div>FortressStack V2 • Shivam ITCS Autonomous AI Fleet • Port 8096</div>
        <div>Air-Gap Mandate: <span style={{ color: '#10b981' }}>ENFORCED</span> • Zero Cloud Egress: <span style={{ color: '#38bdf8' }}>ACTIVE</span></div>
      </footer>
    </div>
  );
}
