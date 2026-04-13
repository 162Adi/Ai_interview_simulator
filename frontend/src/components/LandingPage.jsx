import React, { useEffect, useState } from 'react';

const LandingPage = ({ onStart }) => {
  const [mounted, setMounted] = useState(false);

  useEffect(() => {
    setMounted(true);
  }, []);

  return (
    <div className={`landing-container ${mounted ? 'visible' : ''}`}>
      <div className="cube-wrapper">
        <div className="cube">
          <div className="face front">Evaluating</div>
          <div className="face back">Multi-Modal</div>
          <div className="face right">AI Engine</div>
          <div className="face left">Analysis</div>
          <div className="face top">Vision</div>
          <div className="face bottom">NLP Core</div>
        </div>
      </div>
      
      <div className="landing-content glass-panel">
        <h1 className="landing-title">Advanced AI Interviewer</h1>
        <p className="landing-subtitle">
          Test your Domain Knowledge seamlessly with live Semantic matching, Vocal Cadence analysis, and Real-time Vision Tracking.
        </p>
        <button className="btn btn-primary start-button" onClick={onStart}>
          Initialize Interview Engine
        </button>
      </div>

      <style>{`
        .landing-container {
          height: 100vh;
          display: flex;
          flex-direction: column;
          align-items: center;
          justify-content: center;
          background: radial-gradient(circle at center, #1a1a2e 0%, #0a0a0f 100%);
          opacity: 0;
          transition: opacity 1s ease-in-out;
          perspective: 1000px;
        }
        
        .landing-container.visible {
          opacity: 1;
        }

        .cube-wrapper {
          width: 200px;
          height: 200px;
          margin-bottom: 4rem;
          perspective: 800px;
        }

        .cube {
          width: 100%;
          height: 100%;
          position: relative;
          transform-style: preserve-3d;
          animation: spinCube 8s infinite linear;
        }

        .face {
          position: absolute;
          width: 200px;
          height: 200px;
          background: rgba(255, 255, 255, 0.05);
          border: 1px solid rgba(255, 255, 255, 0.3);
          box-shadow: 0 0 20px rgba(0, 153, 255, 0.2) inset;
          display: flex;
          align-items: center;
          justify-content: center;
          font-size: 1.5rem;
          font-weight: bold;
          color: #a0c4ff;
          text-shadow: 0 0 10px rgba(160, 196, 255, 0.8);
          backdrop-filter: blur(4px);
        }

        .front  { transform: translateZ(100px); }
        .back   { transform: rotateY(180deg) translateZ(100px); }
        .right  { transform: rotateY(90deg) translateZ(100px); }
        .left   { transform: rotateY(-90deg) translateZ(100px); }
        .top    { transform: rotateX(90deg) translateZ(100px); }
        .bottom { transform: rotateX(-90deg) translateZ(100px); }

        @keyframes spinCube {
          0% { transform: rotateX(0deg) rotateY(0deg) rotateZ(0deg); }
          100% { transform: rotateX(360deg) rotateY(360deg) rotateZ(360deg); }
        }

        .landing-content {
          text-align: center;
          padding: 3rem 4rem;
          max-width: 650px;
          transform: translateY(20px);
          animation: slideUp 1s ease-out forwards;
          animation-delay: 0.5s;
          opacity: 0;
        }

        .landing-title {
          font-size: 3rem;
          background: linear-gradient(90deg, #b8c6fb, #a0c4ff);
          -webkit-background-clip: text;
          -webkit-text-fill-color: transparent;
          margin-bottom: 1rem;
          font-weight: 800;
          letter-spacing: 2px;
        }

        .landing-subtitle {
          font-size: 1.2rem;
          color: #8f9bb3;
          margin-bottom: 2.5rem;
          line-height: 1.6;
        }

        .start-button {
          font-size: 1.2rem;
          padding: 1rem 3rem;
          letter-spacing: 1px;
          text-transform: uppercase;
          box-shadow: 0 0 20px rgba(0, 102, 255, 0.5);
          transition: all 0.3s ease;
        }

        .start-button:hover {
          transform: scale(1.05);
          box-shadow: 0 0 30px rgba(0, 102, 255, 0.8);
        }

        @keyframes slideUp {
          from {
            opacity: 0;
            transform: translateY(20px);
          }
          to {
            opacity: 1;
            transform: translateY(0);
          }
        }
      `}</style>
    </div>
  );
};

export default LandingPage;
