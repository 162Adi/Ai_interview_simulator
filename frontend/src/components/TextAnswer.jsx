import React, { useState } from 'react';

const TextAnswer = ({ question, idealAnswer, category, keywords, onEvaluationComplete }) => {
  const [text, setText] = useState('');
  const [isProcessing, setIsProcessing] = useState(false);

  const submitText = async () => {
    if (!text.trim()) return;
    setIsProcessing(true);
    
    try {
      const response = await fetch('http://localhost:8000/api/interview/evaluate-answer', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ 
          user_answer: text,
          ideal_answer: idealAnswer || 'Placeholder answer',
          category: category || 'DSA',
          keywords: keywords || []
        })
      });
      
      const data = await response.json();
      
      // Synthesize a pseudo response object to match the audio evaluation format
      // so the App can consume it easily without maintaining separate state fusions.
      onEvaluationComplete({
        nlp_score: data.score,
        final_voice_score: null, // Indicates no voice
      });
    } catch (err) {
      console.error("Evaluation error:", err);
    } finally {
      setIsProcessing(false);
    }
  };

  if (!question) {
    return <div className="glass-panel" style={{ padding: '1rem', textAlign: 'center' }}>Please generate a question first.</div>;
  }

  return (
    <div className="glass-panel" style={{ padding: '1.5rem' }}>
      <h3 style={{ marginBottom: '1rem' }}>Answer Execution (Text)</h3>
      
      <textarea
        value={text}
        onChange={(e) => setText(e.target.value)}
        placeholder="Type your answer here..."
        style={{
          width: '100%',
          minHeight: '120px',
          padding: '1rem',
          borderRadius: '8px',
          background: 'rgba(255,255,255,0.05)',
          color: 'white',
          border: '1px solid var(--border-color)',
          marginBottom: '1rem',
          fontFamily: 'inherit'
        }}
        disabled={isProcessing}
      />
      
      <button className="btn btn-primary" onClick={submitText} disabled={isProcessing || !text.trim()}>
        {isProcessing ? 'Evaluating Semantics...' : 'Submit Text Answer'}
      </button>
    </div>
  );
};

export default TextAnswer;
