from fastapi import APIRouter, File, UploadFile, HTTPException, Form
from pydantic import BaseModel
import os
import json
import torch
import librosa
import numpy as np
import tempfile
import sys
import random

try:
    from backend.services.evaluation_engine import HybridEvaluator
    from backend.services.audio_processing import AudioProcessor
    from backend.services.score_fusion import ScoreFusionEngine
except ImportError:
    import sys
    sys.path.append("..")
    from services.evaluation_engine import HybridEvaluator
    from services.audio_processing import AudioProcessor
    from services.score_fusion import ScoreFusionEngine

try:
    import google.generativeai as genai
except ImportError:
    genai = None

import whisper

router = APIRouter()

evaluator = HybridEvaluator()
audio_processor = AudioProcessor()

try:
    print("Loading Whisper STT model...")
    stt_model = whisper.load_model("base")
except Exception as e:
    print(f"STT Model Load Error: {e}")
    stt_model = None

VOICE_MODEL_PATH = "../models/voice_model/rf_voice_model.pkl"
try:
    if os.path.exists(VOICE_MODEL_PATH):
        with open(VOICE_MODEL_PATH, "rb") as f:
            voice_model = pickle.load(f)
    else:
        voice_model = None
except:
    voice_model = None

class QuestionRequest(BaseModel):
    topic: str
    difficulty: str = "medium"
    asked_ids: list = []

class AnswerEvalRequest(BaseModel):
    ideal_answer: str
    user_answer: str
    keywords: list = []
    category: str = "DSA"

class FeedbackRequest(BaseModel):
    log: list
    topic: str
    average_behavior: float

class FusionRequest(BaseModel):
    log: list
    behavior_score: float

@router.post("/fusion-matrix")
async def get_fusion_matrix(req: FusionRequest):
    try:
        total_tech = sum(x.get("tech_score", 0) for x in req.log)
        avg_tech = total_tech / len(req.log) if req.log else 0
        
        # Voice scores shouldn't exist if answered in text, frontend has overall_fusion per answer
        mode = "text"
        
        fusion_outputs = ScoreFusionEngine.calculate_final_fusion(
            tech_score=avg_tech / 10.0, 
            voice_score=None, # In multi-modal log, we would parse this if populated
            behavior_score=req.behavior_score,
            mode=mode
        )
        return fusion_outputs
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/generate-question")
async def generate_question(req: QuestionRequest):
    # Determine accurate dataset from topic
    if "DSA" in req.topic:
        file_path = "../datasets/dsa_dataset.json"
    elif "Aptitude" in req.topic:
        file_path = "../datasets/aptitude_dataset.json"
    else:
        file_path = "../datasets/dsa_dataset.json"
        
    if os.path.exists(file_path):
        with open(file_path, "r", encoding="utf-8") as f:
            dataset = json.load(f)
            
        # Filter out what's been asked globally across the array
        available = [q for q in dataset if q.get("id") not in req.asked_ids]
        
        # Try to match strict difficulty boundaries
        difficulty_matched = [q for q in available if q.get("difficulty", "").lower() == req.difficulty.lower()]
        
        if difficulty_matched:
            return random.choice(difficulty_matched)
        elif available:
            return random.choice(available)
            
    return {
        "id": -1,
        "question": f"Explain the core principles of {req.topic} in a {req.difficulty} context.",
        "ideal_answer": f"This is a placeholder ideal answer highlighting the key concepts for {req.topic} since the procedural local storage wasn't found.",
        "keywords": ["concepts", "principles"]
    }

@router.post("/evaluate-answer")
async def evaluate_answer(req: AnswerEvalRequest):
    result = evaluator.evaluate(req.user_answer, req.ideal_answer, req.keywords, req.category)
    # The frontend expects a 0-100 score matrix historically, let's scale the /10 score up to /100 temporarily for UI compat.
    result["score"] = result["score"] * 10
    return result

@router.post("/evaluate-voice")
async def evaluate_voice(
    audio: UploadFile = File(...),
    ideal_answer: str = Form("Placeholder"),
    category: str = Form("DSA"),
    keywords: str = Form("[]")
):
    """
    Receives an audio blob, runs Whisper STT -> text_similarity -> librosa extraction -> Voice Model
    """
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as temp_audio:
            temp_audio.write(await audio.read())
            temp_path = temp_audio.name
            
        # 1. STT
        if stt_model:
            result = stt_model.transcribe(temp_path, fp16=False)
            transcribed_text = result["text"]
        else:
            transcribed_text = "Dummy transcription."
            
        # 2. NLP Eval (Hybrid Rule Engine)
        # Attempt to extract keywords from form or pass empty
        try:
            kw_list = json.loads(keywords)
        except:
            kw_list = []
            
        nlp_result = evaluator.evaluate(transcribed_text, ideal_answer, kw_list, category) 
        nlp_score = nlp_result["score"] * 10 # Scale to 100
            
        # 3. Audio Features (Librosa DSP Custom Engine)
        metrics = audio_processor.extract_features(temp_path)
            
        # 4. Custom Voice Score
        fluency = metrics["fluency_score"] * 10
        confidence = metrics["confidence_score"] * 10
            
        voice_score = max(0, min(100, (fluency + confidence) / 2))
        final_fusion_voice = 0.5 * nlp_score + 0.5 * voice_score
        
        os.unlink(temp_path)
        
        return {
            "text_identified": transcribed_text,
            "nlp_score": round(nlp_score, 2),
            "voice_features": metrics,
            "fluency_score": max(0, min(100, round(fluency, 2))),
            "confidence_score": max(0, min(100, round(confidence, 2))),
            "final_voice_score": max(0, min(100, round(final_fusion_voice, 2)))
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "AIzaSyDTrZJqBmRw8Ck6ReGIyS5o-RPJy1pEp8g")

@router.post("/interview-feedback")
async def get_interview_feedback(req: FeedbackRequest):
    if genai and GEMINI_API_KEY:
        genai.configure(api_key=GEMINI_API_KEY)
        model = genai.GenerativeModel('gemini-2.5-flash')
        
        log_text = "\n".join([f"Q: {x['question']}\nIdeal: {x['ideal_answer']}\nUser answered: {x['user_text']}\nScore: {x['tech_score']}%" for x in req.log])
        
        prompt = f"""You are an expert AI Interviewer wrapping up a {req.topic} interview.
Here is the log of the 3 questions asked, the ideal answers, and the user's responses, along with semantic scores.
\n{log_text}\n
The user's overall behavior tracking score (eye contact/cheating detection) was {req.average_behavior}/100. 
Provide constructive, detailed, professional feedback based on these answers. Structure it nicely with bullet points. Identify exact areas where they lacked depth or were fundamentally incorrect. Strictly output plain text (or markdown), no json."""

        try:
            resp = model.generate_content(prompt)
            return {"feedback": resp.text}
        except Exception as e:
            # Fallback to local heuristic feedback if Google API Quota is Exceeded
            fallback_feedback = f"### System API Quota Exceeded\n\nThe Google Gemini API failed to generate a live response due to token limits. However, based on your local metrics:\n\n- **Technical Average**: {sum([x['tech_score'] for x in req.log])/len(req.log):.1f}%\n- **Behavioral Integrity**: {req.average_behavior} / 100\n\nYour performance was computationally logged. Please review your specific phase scores above."
            return {"feedback": fallback_feedback}
            
    return {"feedback": "Gemini API Key missing! Cannot provide final synthesis feedback."}
