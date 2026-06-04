import React, { useState } from 'react';
import CameraView from './components/CameraView';
import AudioRecorder from './components/AudioRecorder';
import TextAnswer from './components/TextAnswer';
import ScoreDashboard from './components/ScoreDashboard';
import LandingPage from './components/LandingPage';

const difficulties = ['easy', 'medium', 'hard'];

function App() {
  const [hasStarted, setHasStarted] = useState(false);
  const [topic, setTopic] = useState('Data Structures and Algorithms (DSA)');
  
  const [questionIndex, setQuestionIndex] = useState(0);
  const [questionData, setQuestionData] = useState(null);
  const [askedIds, setAskedIds] = useState([]);
  
  const [scores, setScores] = useState({
    tech: null,
    voice: null,
    behavior: 100,
    finalScore: null
  });
  const [behaviorFlags, setBehaviorFlags] = useState([]);
  const [isGenerating, setIsGenerating] = useState(false);
  
  const [answerMode, setAnswerMode] = useState('text'); // 'text' or 'voice'
  const [terminated, setTerminated] = useState({ isTerminated: false, reason: "" });

  const [interviewLog, setInterviewLog] = useState([]);
  const [isInterviewComplete, setIsInterviewComplete] = useState(false);
  const [finalFeedback, setFinalFeedback] = useState("");
  const [finalMetrics, setFinalMetrics] = useState(null);
  const [isParsingFeedback, setIsParsingFeedback] = useState(false);

  const generateQuestion = async () => {
    setIsGenerating(true);
    try {
      const response = await fetch('http://localhost:8000/api/interview/generate-question', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ topic, difficulty: difficulties[questionIndex], asked_ids: askedIds })
      });
      const data = await response.json();
      setQuestionData(data);
      if (data.id) {
        setAskedIds(prev => [...prev, data.id]);
      }
      // Reset tech/voice scores for new question, keep behavior intact
      setScores(prev => ({ ...prev, tech: null, voice: null, finalScore: null }));
    } catch (err) {
      console.error(err);
    } finally {
      setIsGenerating(false);
    }
  };

  const handleBehaviorUpdate = ({ score, flags, terminate, reason }) => {
    if (terminate) {
      setTerminated({ isTerminated: true, reason });
      return;
    }
    if (score !== undefined) {
      setScores(prev => ({ ...prev, behavior: score }));
    }
    if (flags !== undefined) {
      setBehaviorFlags(flags);
    }
  };

  const handleEvaluation = (evalData) => {
    let finalFused = 0;
    
    // Calculate fusion score
    if (evalData.final_voice_score !== null) {
      finalFused = (evalData.nlp_score * 0.5) + (evalData.final_voice_score * 0.3) + (scores.behavior * 0.2);
    } else {
      finalFused = (evalData.nlp_score * 0.8) + (scores.behavior * 0.2);
    }
    
    setScores(prev => ({
      ...prev,
      tech: evalData.nlp_score,
      voice: evalData.final_voice_score ?? 'N/A',
      finalScore: parseInt(finalFused)
    }));

    // Save to log
    const entry = {
      difficulty: difficulties[questionIndex],
      question: questionData?.question,
      ideal_answer: questionData?.ideal_answer,
      user_text: evalData.text_identified ?? "Text submission",
      tech_score: evalData.nlp_score,
      overall_fusion: finalFused
    };
    
    setInterviewLog(prev => [...prev, entry]);
    setQuestionData(null); // Clear question to prompt next

    if (questionIndex >= 2) {
      setIsInterviewComplete(true);
    } else {
      setQuestionIndex(prev => prev + 1);
    }
  };

  const submitForFinalFeedback = async () => {
    setIsParsingFeedback(true);
    try {
      // 1. Fetch Text Feedback
      const fResponse = await fetch('http://localhost:8000/api/interview/interview-feedback', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ log: interviewLog, topic: topic, average_behavior: scores.behavior })
      });
      const fData = await fResponse.json();
      setFinalFeedback(fData.feedback);
      
      // 2. Fetch Structured Final Metrics
      const mResponse = await fetch('http://localhost:8000/api/interview/fusion-matrix', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ log: interviewLog, behavior_score: scores.behavior })
      });
      const mData = await mResponse.json();
      setFinalMetrics(mData);
    } catch (err) {
      console.error(err);
      setFinalFeedback("Failed to fetch API feedback.");
    } finally {
      setIsParsingFeedback(false);
    }
  };

  if (!hasStarted) {
    return <LandingPage onStart={() => setHasStarted(true)} />;
  }

  if (terminated.isTerminated) {
    return (
      <div style={{ height: '100vh', display: 'flex', alignItems: 'center', justifyContent: 'center', background: '#0a0a0f' }}>
        <div className="glass-panel" style={{ padding: '4rem', textAlign: 'center', border: '1px solid #ff4757', background: 'rgba(255, 71, 87, 0.05)' }}>
          <h1 style={{ color: '#ff4757', fontSize: '3rem', marginBottom: '1rem' }}>INTERVIEW TERMINATED</h1>
          <p style={{ color: '#ffb8b8', fontSize: '1.2rem' }}>{terminated.reason}</p>
          <p style={{ marginTop: '2rem', color: '#9aa0a6' }}>Please contact support.</p>
        </div>
      </div>
    );
  }

  if (isInterviewComplete) {
     const averageScore = interviewLog.length > 0 ? (interviewLog.reduce((acc, curr) => acc + curr.overall_fusion, 0) / interviewLog.length).toFixed(1) : 0;
     return (
       <div className="layout-container" style={{ justifyContent: 'center', marginTop: '4rem' }}>
         <div className="glass-panel" style={{ padding: '3rem', maxWidth: '800px', width: '100%' }}>
            <h2>Interview Complete</h2>
            <p>You have successfully completed all 3 phases (Easy, Medium, Hard).</p>
            <div style={{ margin: '2rem 0', padding: '2rem', border: '1px solid rgba(0, 255, 136, 0.3)', borderRadius: '12px', textAlign: 'center', background: 'rgba(0, 255, 136, 0.05)' }}>
               <h3 style={{ fontSize: '1.2rem', color: '#a0c4ff', marginBottom: '0.5rem' }}>Final Computed Average</h3>
               <div style={{ fontSize: '4rem', fontWeight: 'bold', color: 'var(--success)' }}>{averageScore} <span style={{fontSize: '1.5rem', color: '#666'}}>/ 100</span></div>
               
               {finalMetrics && (
                   <div style={{ display: 'flex', justifyContent: 'center', gap: '2rem', marginTop: '1.5rem', paddingTop: '1.5rem', borderTop: '1px solid rgba(255,255,255,0.1)' }}>
                       <div>
                           <p style={{ color: '#8f9bb3' }}>Tech Rating</p>
                           <p style={{ fontSize: '1.5rem', fontWeight: 'bold' }}>{finalMetrics.technical_rating_100}%</p>
                       </div>
                       <div>
                           <p style={{ color: '#8f9bb3' }}>HR Rating</p>
                           <p style={{ fontSize: '1.5rem', fontWeight: 'bold' }}>{finalMetrics.hr_rating_100}%</p>
                       </div>
                   </div>
               )}
            </div>

            {finalMetrics && (
               <div style={{ margin: '1rem 0', padding: '1rem', background: finalMetrics.hire_recommendation.includes('HIRE') ? 'rgba(0, 255, 136, 0.1)' : 'rgba(255, 71, 87, 0.1)', border: finalMetrics.hire_recommendation.includes('HIRE') ? '1px solid var(--success)' : '1px solid #ff4757', borderRadius: '8px', textAlign: 'center' }}>
                  <h3 style={{ margin: 0, color: finalMetrics.hire_recommendation.includes('HIRE') ? 'var(--success)' : '#ff4757' }}>
                      Status Decision: {finalMetrics.hire_recommendation}
                  </h3>
               </div>
            )}
            
            <div style={{ marginTop: '2rem' }}>
               {finalFeedback ? (
                  <div style={{ padding: '1.5rem', background: 'rgba(255,255,255,0.05)', borderRadius: '8px' }}>
                    <h3 style={{ color: 'var(--success)' }}>AI Feedback Analysis:</h3>
                    <p style={{ whiteSpace: 'pre-wrap', lineHeight: '1.6', marginTop: '1rem' }}>{finalFeedback}</p>
                  </div>
               ) : (
                  <button className="btn btn-primary" onClick={submitForFinalFeedback} disabled={isParsingFeedback}>
                    {isParsingFeedback ? 'Requesting AI Deep Analysis...' : 'Generate Comprehensive Feedback'}
                  </button>
               )}
            </div>
         </div>
       </div>
     );
  }

  return (
    <>
      <div className="title">AI Interview Evaluation System - Stage: {questionIndex + 1}/3</div>
      
      <div className="layout-container">
        <div style={{ display: 'flex', flexDirection: 'column', gap: '2rem' }}>
          <CameraView setBehaviorScores={handleBehaviorUpdate} />
          
          <div className="glass-panel" style={{ padding: '1.5rem' }}>
            <h3>Phase Setup ({difficulties[questionIndex].toUpperCase()})</h3>
            <div className="control-bar">
              <select 
                value={topic} 
                onChange={e => setTopic(e.target.value)}
                disabled={questionIndex > 0} // Lock topic once started
                style={{ padding: '0.75rem', borderRadius: '8px', border: 'none', width: '100%', background: 'rgba(255,255,255,0.1)', color: 'white', fontSize: '1rem' }}
              >
                <option value="Data Structures and Algorithms (DSA)">Data Structures and Algorithms (DSA)</option>
                <option value="Aptitude">Aptitude</option>
              </select>
              <button className="btn btn-primary" onClick={generateQuestion} disabled={isGenerating || questionData != null}>
                {isGenerating ? 'Generating...' : `Draw ${difficulties[questionIndex]} Question`}
              </button>
            </div>
            
            {questionData && (
              <div className="question-box">
                <h4 style={{ color: 'var(--success)', marginBottom: '0.5rem' }}>AI Interviewer asks:</h4>
                <p style={{ fontSize: '1.1rem', lineHeight: '1.5' }}>{questionData.question}</p>
              </div>
            )}
          </div>

          <div className="glass-panel" style={{ padding: '1.5rem', opacity: questionData ? 1 : 0.5, pointerEvents: questionData ? 'auto' : 'none' }}>
             <div style={{ display: 'flex', gap: '1rem', marginBottom: '1.5rem' }}>
               <button 
                  className={`btn ${answerMode === 'text' ? 'btn-primary' : ''}`} 
                  style={{ flex: 1, background: answerMode !== 'text' ? 'rgba(255,255,255,0.1)' : '' }}
                  onClick={() => setAnswerMode('text')}
               >
                 📝 Answer via Text
               </button>
               <button 
                  className={`btn ${answerMode === 'voice' ? 'btn-primary' : ''}`}
                  style={{ flex: 1, background: answerMode !== 'voice' ? 'rgba(255,255,255,0.1)' : '' }}
                  onClick={() => setAnswerMode('voice')}
               >
                 🎤 Answer via Voice
               </button>
             </div>

             {answerMode === 'text' ? (
                <TextAnswer 
                  question={questionData?.question} 
                  idealAnswer={questionData?.ideal_answer} 
                  category={questionData?.category}
                  keywords={questionData?.keywords}
                  onEvaluationComplete={handleEvaluation} 
                />
             ) : (
                <AudioRecorder 
                  question={questionData?.question} 
                  idealAnswer={questionData?.ideal_answer} 
                  category={questionData?.category}
                  keywords={questionData?.keywords}
                  onEvaluationComplete={handleEvaluation} 
                />
             )}
          </div>

        </div>

        <ScoreDashboard scores={scores} flags={behaviorFlags} />
      </div>
    </>
  );
}

export default App;
