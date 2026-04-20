import React, { useRef, useEffect, useState } from 'react';

const CameraView = ({ setBehaviorScores }) => {
  const videoRef = useRef(null);
  const canvasRef = useRef(null);
  const wsRef = useRef(null);
  const [isRecording, setIsRecording] = useState(false);

  useEffect(() => {
    // Setup WebSocket matching FastAPI's router prefix
    wsRef.current = new WebSocket('ws://localhost:8000/api/vision/ws/vision');
    
    wsRef.current.onopen = () => {
      console.log('Vision WS connected');
    };
    
    wsRef.current.onmessage = (event) => {
      const data = JSON.parse(event.data);
      if(data.error) return;
      
      if(data.terminate) {
        setBehaviorScores({ terminate: true, reason: data.reason });
        return;
      }
      
      setBehaviorScores({
        score: data.behavior_score,
        flags: data.flags,
        terminate: false
      });
    };

    return () => {
      if(wsRef.current) wsRef.current.close();
    };
  }, []);

  useEffect(() => {
    const startCamera = async () => {
      try {
        const stream = await navigator.mediaDevices.getUserMedia({ video: true });
        if (videoRef.current) {
          videoRef.current.srcObject = stream;
          setIsRecording(true);
        }
      } catch (err) {
        console.error("Camera access denied:", err);
      }
    };
    startCamera();
  }, []);

  useEffect(() => {
    // Frame transmission loop
    const interval = setInterval(() => {
      if (isRecording && videoRef.current && canvasRef.current && wsRef.current?.readyState === WebSocket.OPEN) {
        const context = canvasRef.current.getContext('2d');
        canvasRef.current.width = videoRef.current.videoWidth;
        canvasRef.current.height = videoRef.current.videoHeight;
        context.drawImage(videoRef.current, 0, 0, canvasRef.current.width, canvasRef.current.height);
        
        // Convert to base64
        const dataUrl = canvasRef.current.toDataURL('image/jpeg', 0.5);
        wsRef.current.send(dataUrl);
      }
    }, 1000); // Send 1 frame per second to not overload backend

    return () => clearInterval(interval);
  }, [isRecording]);

  return (
    <div className="video-container">
      <video ref={videoRef} autoPlay playsInline muted />
      <canvas ref={canvasRef} style={{ display: 'none' }} />
      {isRecording && (
        <div className="recording-indicator">
          <div className="recording-dot"></div>
          VISION AI ACTIVE
        </div>
      )}
    </div>
  );
};

export default CameraView;
