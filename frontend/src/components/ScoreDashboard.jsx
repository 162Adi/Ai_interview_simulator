import React from 'react';

const ScoreDashboard = ({ scores, flags }) => {
  return (
    <div className="status-panel glass-panel">
      <h2 style={{ textAlign: 'center', marginBottom: '1rem' }}>Live Dashboard</h2>
      
      <div className="score-card glass-panel" style={{ background: 'rgba(46, 213, 115, 0.1)', border: '1px solid rgba(46, 213, 115, 0.3)' }}>
        <div className="score-label">Final Evaluation Score</div>
        <div className="score-value">{scores.finalScore ?? '--'}</div>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem' }}>
        <div className="score-card glass-panel">
          <div className="score-label">Technical</div>
          <div className="score-value" style={{ fontSize: '2rem' }}>{scores.tech ?? '--'}</div>
        </div>
        <div className="score-card glass-panel">
          <div className="score-label">Voice Fluency</div>
          <div className="score-value" style={{ fontSize: '2rem' }}>{scores.voice ?? '--'}</div>
        </div>
        <div className="score-card glass-panel">
          <div className="score-label">Behavior</div>
          <div className="score-value" style={{ fontSize: '2rem', color: scores.behavior < 50 ? '#ff4757' : '#2ed573' }}>
            {scores.behavior ?? '--'}
          </div>
        </div>
      </div>

      {flags && flags.length > 0 && (
        <div className="flags-container glass-panel" style={{ padding: '1rem', marginTop: '1rem' }}>
          <h3 style={{ color: '#ff4757', marginBottom: '0.5rem', fontSize: '1rem' }}>⚠️ Behavioral Alerts</h3>
          {flags.map((flag, idx) => (
            <div key={idx} className="flag-alert">
              {flag}
            </div>
          ))}
        </div>
      )}
    </div>
  );
};

export default ScoreDashboard;
