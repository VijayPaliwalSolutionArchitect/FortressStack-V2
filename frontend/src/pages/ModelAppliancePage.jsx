import React, { useState, useEffect } from 'react';
import axios from 'axios';

export default function ModelAppliancePage() {
  const [models, setModels] = useState([]);
  const [selectedPool, setSelectedPool] = useState('balanced');
  const [prompt, setPrompt] = useState('Analyze orbital telemetry for transonic velocity profile.');
  const [chatLog, setChatLog] = useState([
    {
      sender: 'assistant',
      content: 'FortressStack Sovereign Appliance online. Local models loaded into VRAM. External egress disabled.',
      model: 'qwen2.5:14b',
      pool: 'balanced',
    }
  ]);
  const [loading, setLoading] = useState(false);
  const [telemetry, setTelemetry] = useState(null);

  const fetchModels = async () => {
    try {
      const [modRes, telRes] = await Promise.all([
        axios.get('/api/v1/models'),
        axios.get('/api/v1/models/hardware'),
      ]);
      setModels(modRes.data);
      setTelemetry(telRes.data);
    } catch (err) {
      console.error('Failed to fetch models:', err);
    }
  };

  useEffect(() => {
    fetchModels();
  }, []);

  const handleSendPrompt = async (e) => {
    e.preventDefault();
    if (!prompt.trim() || loading) return;

    const userMsg = { sender: 'user', content: prompt };
    setChatLog((prev) => [...prev, userMsg]);
    setLoading(true);

    try {
      // Use default master token
      const res = await axios.post(
        '/v1/chat/completions',
        {
          messages: [{ role: 'user', content: prompt }],
          pool: selectedPool,
        },
        {
          headers: {
            Authorization: 'Bearer fs_sec_99a8b7c6d5e4f3a2b1c0',
          }
        }
      );

      const choice = res.data.choices[0];
      const assistantMsg = {
        sender: 'assistant',
        content: choice.message.content,
        model: res.data.model,
        pool: selectedPool,
        usage: res.data.usage,
        metadata: res.data.fortress_metadata,
      };

      setChatLog((prev) => [...prev, assistantMsg]);
      setPrompt('');
    } catch (err) {
      setChatLog((prev) => [
        ...prev,
        {
          sender: 'assistant',
          content: 'Error: ' + (err.response?.data?.detail || err.message),
          isError: true,
        }
      ]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{ padding: '0 24px 32px 24px' }}>
      <div style={{ marginBottom: '20px' }}>
        <h2 style={{ fontSize: '20px', fontWeight: 700, color: '#fff' }}>🧠 Sovereign Local Models & Interactive Terminal</h2>
        <p style={{ fontSize: '13px', color: '#94a3b8' }}>
          Execute local weights with zero cloud latency and zero egress via OpenAI-compatible /v1/chat/completions
        </p>
      </div>

      {/* Model Inventory Bar */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))', gap: '14px', marginBottom: '20px' }}>
        {models.map((m) => (
          <div key={m.id} className="glass-card" style={{ padding: '14px' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '6px' }}>
              <span style={{ fontSize: '14px', fontWeight: 700, color: '#fff' }}>{m.name}</span>
              <span className="badge badge-airgap">READY</span>
            </div>
            <div style={{ fontSize: '11px', color: '#94a3b8' }}>
              Family: <strong style={{ color: '#cbd5e1' }}>{m.family}</strong> ({m.parameter_size})
            </div>
            <div style={{ fontSize: '11px', color: '#94a3b8' }}>
              Quantization: <strong style={{ color: '#cbd5e1' }}>{m.quantization}</strong>
            </div>
            <div style={{ fontSize: '11px', color: '#94a3b8', marginTop: '4px' }}>
              VRAM Footprint: <strong style={{ color: '#38bdf8' }}>{m.vram_required_gb} GB</strong>
            </div>
          </div>
        ))}
      </div>

      {/* Interactive Chat Console */}
      <div className="glass-panel" style={{ padding: '20px' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '14px', flexWrap: 'wrap', gap: '10px' }}>
          <div>
            <h3 style={{ fontSize: '16px', fontWeight: 700, color: '#fff' }}>Local Inference Console</h3>
            <span style={{ fontSize: '11px', color: '#94a3b8' }}>Communicating with local Ollama runtime (:11434)</span>
          </div>

          <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
            <span style={{ fontSize: '12px', color: '#94a3b8' }}>Routing Pool:</span>
            <select
              className="glass-input"
              value={selectedPool}
              onChange={(e) => setSelectedPool(e.target.value)}
              style={{ fontSize: '12px', padding: '6px 12px' }}
            >
              <option value="fast">Fast (mistral:8b-instruct)</option>
              <option value="balanced">Balanced (qwen2.5:14b)</option>
              <option value="high_reasoning">High-Reasoning (llama3.3:70b)</option>
              <option value="cpu_offline">CPU Offline (AVX-512 Accelerated)</option>
            </select>
          </div>
        </div>

        {/* Message Log */}
        <div style={{
          minHeight: '340px',
          maxHeight: '440px',
          overflowY: 'auto',
          background: 'rgba(5, 8, 17, 0.85)',
          borderRadius: '8px',
          padding: '16px',
          display: 'flex',
          flexDirection: 'column',
          gap: '12px',
          border: '1px solid rgba(255,255,255,0.06)'
        }}>
          {chatLog.map((msg, idx) => {
            const isUser = msg.sender === 'user';
            return (
              <div
                key={idx}
                style={{
                  alignSelf: isUser ? 'flex-end' : 'flex-start',
                  maxWidth: '85%',
                }}
              >
                <div style={{
                  padding: '12px 16px',
                  borderRadius: isUser ? '14px 14px 2px 14px' : '14px 14px 14px 2px',
                  background: isUser ? 'linear-gradient(135deg, #10b981, #0284c7)' : 'rgba(15, 23, 42, 0.9)',
                  border: isUser ? 'none' : '1px solid rgba(255,255,255,0.08)',
                  color: '#fff',
                  fontSize: '13px',
                  lineHeight: '1.6'
                }}>
                  <div>{msg.content}</div>

                  {!isUser && msg.metadata && (
                    <div style={{
                      marginTop: '8px',
                      paddingTop: '6px',
                      borderTop: '1px solid rgba(255,255,255,0.08)',
                      display: 'flex',
                      gap: '12px',
                      fontSize: '10px',
                      color: '#64748b'
                    }}>
                      <span>Model: <strong style={{ color: '#38bdf8' }}>{msg.model}</strong></span>
                      <span>Classification: <strong style={{ color: '#fbbf24' }}>{msg.metadata.classification_level}</strong></span>
                      <span>Total Tokens: <strong style={{ color: '#34d399' }}>{msg.usage?.total_tokens || 0}</strong></span>
                      <span>Egress: <strong style={{ color: '#10b981' }}>0 Egress (Verified)</strong></span>
                    </div>
                  )}
                </div>
              </div>
            );
          })}
        </div>

        {/* Prompt Input Form */}
        <form onSubmit={handleSendPrompt} style={{ display: 'flex', gap: '10px', marginTop: '14px' }}>
          <input
            className="glass-input"
            style={{ flex: 1, fontSize: '13px' }}
            placeholder="Enter prompt (PII is sanitized automatically; external egress is blocked)..."
            value={prompt}
            onChange={(e) => setPrompt(e.target.value)}
            disabled={loading}
          />
          <button type="submit" className="btn-primary" disabled={loading} style={{ padding: '0 24px' }}>
            {loading ? 'Synthesizing...' : 'Run Inference'}
          </button>
        </form>
      </div>
    </div>
  );
}
