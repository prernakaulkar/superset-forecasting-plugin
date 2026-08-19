import React, { useState } from 'react';

const API_BASE = 'http://localhost:8080';

export default function ForecastPlugin() {
  const [file, setFile] = useState(null);
  const [headers, setHeaders] = useState([]);
  const [dateCol, setDateCol] = useState('');
  const [valueCol, setValueCol] = useState('');
  const [periods, setPeriods] = useState(90);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');

  const handleFile = (e) => {
    const f = e.target.files[0];
    if (!f) return;
    const reader = new FileReader();
    reader.onload = (ev) => {
      const text = ev.target.result;
      const cols = text.split('\n')[0].split(',').map(h => h.trim().replace(/"/g, ''));
      setHeaders(cols);
      setFile(f);
      // Auto detect
      const lower = cols.map(c => c.toLowerCase());
      const dateGuess = cols.find((_, i) => ['date','time','day','ds','period'].some(k => lower[i].includes(k)));
      const valueGuess = cols.find((_, i) => ['sales','revenue','value','amount','y','count'].some(k => lower[i].includes(k)));
      if (dateGuess) setDateCol(dateGuess);
      if (valueGuess) setValueCol(valueGuess);
    };
    reader.readAsText(f);
  };

  const runForecast = async () => {
    if (!file || !dateCol || !valueCol) return;
    setLoading(true);
    setError('');
    setResult(null);

    try {
      const formData = new FormData();
      formData.append('file', file);
      formData.append('date_column', dateCol);
      formData.append('value_column', valueCol);
      formData.append('periods', periods);

      const res = await fetch(`${API_BASE}/forecast_file`, {
        method: 'POST',
        body: formData,
      });

      if (!res.ok) throw new Error('Forecast failed');
      const data = await res.json();
      setResult(data);
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{ padding: 24, fontFamily: 'sans-serif', maxWidth: 900 }}>
      <h2 style={{ color: '#20a7c9' }}>📈 Forecasting Plugin</h2>
      
      {/* Upload */}
      <div style={{ marginBottom: 16 }}>
        <label style={{ fontWeight: 600 }}>Upload CSV Dataset:</label><br/>
        <input type="file" accept=".csv" onChange={handleFile} style={{ marginTop: 8 }} />
      </div>

      {/* Column Selection */}
      {headers.length > 0 && (
        <div style={{ display: 'flex', gap: 16, marginBottom: 16, flexWrap: 'wrap' }}>
          <div>
            <label style={{ fontWeight: 600 }}>Date Column:</label><br/>
            <select value={dateCol} onChange={e => setDateCol(e.target.value)} style={{ padding: '6px 12px', marginTop: 4 }}>
              <option value="">Select...</option>
              {headers.map(h => <option key={h} value={h}>{h}</option>)}
            </select>
          </div>
          <div>
            <label style={{ fontWeight: 600 }}>Value Column:</label><br/>
            <select value={valueCol} onChange={e => setValueCol(e.target.value)} style={{ padding: '6px 12px', marginTop: 4 }}>
              <option value="">Select...</option>
              {headers.map(h => <option key={h} value={h}>{h}</option>)}
            </select>
          </div>
          <div>
            <label style={{ fontWeight: 600 }}>Forecast Days:</label><br/>
            <select value={periods} onChange={e => setPeriods(Number(e.target.value))} style={{ padding: '6px 12px', marginTop: 4 }}>
              <option value={7}>7 days</option>
              <option value={30}>30 days</option>
              <option value={90}>90 days</option>
              <option value={180}>180 days</option>
              <option value={365}>1 year</option>
            </select>
          </div>
          <div style={{ display: 'flex', alignItems: 'flex-end' }}>
            <button
              onClick={runForecast}
              disabled={loading}
              style={{ padding: '8px 24px', background: '#20a7c9', color: 'white', border: 'none', borderRadius: 6, cursor: 'pointer', fontWeight: 700 }}
            >
              {loading ? 'Running...' : '▶ Run Forecast'}
            </button>
          </div>
        </div>
      )}

      {/* Error */}
      {error && <div style={{ color: 'red', marginBottom: 16 }}>⚠️ {error}</div>}

      {/* Results */}
      {result && (
        <div>
          <h3>✅ Forecast Results ({result.periods} days)</h3>
          <div style={{ display: 'flex', gap: 16, marginBottom: 16, flexWrap: 'wrap' }}>
            {result.forecast.slice(0, 3).map((r, i) => (
              <div key={i} style={{ padding: '12px 20px', background: '#f0f8ff', borderRadius: 8, border: '1px solid #20a7c9' }}>
                <div style={{ fontSize: 12, color: '#666' }}>{r.ds}</div>
                <div style={{ fontSize: 18, fontWeight: 700, color: '#20a7c9' }}>{r.yhat.toFixed(2)}</div>
                <div style={{ fontSize: 11, color: '#999' }}>{r.yhat_lower.toFixed(0)} — {r.yhat_upper.toFixed(0)}</div>
              </div>
            ))}
          </div>
          
          {/* NLP Summary */}
          <div style={{ padding: 16, background: '#fffbe6', border: '1px solid #fbbf24', borderRadius: 8 }}>
            <strong>🤖 AI Business Insight:</strong>
            <p style={{ margin: '8px 0 0' }}>
              Based on {result.periods}-day forecast, the average predicted value is{' '}
              <strong>{(result.forecast.reduce((s,r) => s + r.yhat, 0) / result.forecast.length).toFixed(2)}</strong>.{' '}
              Peak value of{' '}
              <strong>{Math.max(...result.forecast.map(r => r.yhat)).toFixed(2)}</strong>{' '}
              is expected on{' '}
              <strong>{result.forecast.reduce((m,r) => r.yhat > m.yhat ? r : m).ds}</strong>.{' '}
              Plan resources and inventory accordingly.
            </p>
          </div>
        </div>
      )}
    </div>
  );
}