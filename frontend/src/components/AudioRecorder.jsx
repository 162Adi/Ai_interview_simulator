import React, { useState, useRef } from 'react';

const AudioRecorder = ({ question, idealAnswer, category, keywords, onEvaluationComplete }) => {
  const [isRecording, setIsRecording] = useState(false);
  const [isProcessing, setIsProcessing] = useState(false);
  const [transcript, setTranscript] = useState('');
  const mediaRecorderRef = useRef(null);
  const chunksRef = useRef([]);
  const speechRecRef = useRef(null);

  const startRecording = async () => {
    setTranscript('');
    try {
      const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
      if (SpeechRecognition) {
        speechRecRef.current = new SpeechRecognition();
        speechRecRef.current.continuous = true;
        speechRecRef.current.interimResults = true;
        speechRecRef.current.onresult = (event) => {
          let tempTranscript = '';
          for (let i = 0; i < event.results.length; i++) {
            tempTranscript += event.results[i][0].transcript + ' ';
          }
          setTranscript(tempTranscript);
        };
        speechRecRef.current.start();
      }
    } catch (e) {
      console.log('Speech recognition disabled or unvailable');
    }
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      mediaRecorderRef.current = new MediaRecorder(stream);
      
      mediaRecorderRef.current.ondataavailable = (e) => {
        if (e.data.size > 0) chunksRef.current.push(e.data);
      };

      mediaRecorderRef.current.onstop = processAudio;
      chunksRef.current = [];
      mediaRecorderRef.current.start();
      setIsRecording(true);
    } catch (err) {
      console.error("Audio recording failed:", err);
    }
  };

  const stopRecording = () => {
    if (mediaRecorderRef.current && isRecording) {
      mediaRecorderRef.current.stop();
      setIsRecording(false);
      if (speechRecRef.current) {
        speechRecRef.current.stop();
      }
      // Stop the tracks to turn off the microphone light
      mediaRecorderRef.current.stream.getTracks().forEach(track => track.stop());
    }
  };

  const processAudio = async () => {
    setIsProcessing(true);
    const blob = new Blob(chunksRef.current, { type: 'audio/wav' });
    
    // Create form data to send to backend
    const formData = new FormData();
    formData.append('audio', blob, 'recording.wav');
    formData.append('ideal_answer', idealAnswer || 'Placeholder answer');
    formData.append('category', category || 'DSA');
    formData.append('keywords', JSON.stringify(keywords || []));

    try {
      const response = await fetch('http://localhost:8000/api/interview/evaluate-voice', {
        method: 'POST',
        body: formData,
      });
      
      const data = await response.json();
      onEvaluationComplete(data);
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
      <h3 style={{ marginBottom: '1rem' }}>Answer Execution</h3>
      
      <div style={{ display: 'flex', gap: '1rem', alignItems: 'center' }}>
        {!isRecording ? (
          <button className="btn btn-primary" onClick={startRecording} disabled={isProcessing}>
            {isProcessing ? 'Processing AI Models...' : 'Start Answering'}
          </button>
        ) : (
          <button className="btn btn-danger" onClick={stopRecording}>
            Stop & Submit
          </button>
        )}
        
        {isRecording && <span style={{ color: '#ff4757', animation: 'pulse 1s infinite' }}>● Recording... Speak clearly.</span>}
      </div>
      
      {(isRecording || transcript) && (
         <div style={{ marginTop: '1.5rem', padding: '1rem', background: 'rgba(255,255,255,0.05)', borderRadius: '8px', minHeight: '60px' }}>
            <span style={{ color: '#8f9bb3', fontSize: '0.9rem', marginBottom: '0.5rem', display: 'block' }}>Live Translation:</span>
            <p style={{ fontStyle: 'italic', color: '#a0c4ff' }}>{transcript || "Listening..."}</p>
         </div>
      )}
    </div>
  );
};

export default AudioRecorder;
