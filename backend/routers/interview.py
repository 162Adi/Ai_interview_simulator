from fastapi import APIRouter, File, UploadFile, HTTPException, Form
from pydantic import BaseModel
import os
import json
import torch
import librosa
import numpy as np
import tempfile
try:
    import google.generativeai as genai
except ImportError:
    genai = None

# Mock loaded models
from sentence_transformers import SentenceTransformer, util
import whisper
import pickle

router = APIRouter()

# Load models defensively
TEXT_MODEL_PATH = "../models/text_model"
if os.path.exists(TEXT_MODEL_PATH):
    print("Loading custom text model...")
    text_model = SentenceTransformer(TEXT_MODEL_PATH)
else:
    print("Loading default text model...")
    text_model = SentenceTransformer('all-MiniLM-L6-v2')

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

class AnswerEvalRequest(BaseModel):
    ideal_answer: str
    user_answer: str

class FeedbackRequest(BaseModel):
    log: list
    topic: str
    average_behavior: float

import random

@router.post("/generate-question")
async def generate_question(req: QuestionRequest):
    # Load from pre-generated question bank locally instead of generating dynamically
    bank_path = "../data/question_bank.json"
    if os.path.exists(bank_path):
        with open(bank_path, "r", encoding="utf-8") as f:
            bank = json.load(f)
            
        topic = req.topic
        if topic in bank and len(bank[topic]) > 0:
            return random.choice(bank[topic])
            
    # Fallback if bank is missing or empty
    return {
        "question": f"Explain the core principles of {req.topic} in a {req.difficulty} context.",
        "ideal_answer": "This is a placeholder ideal answer highlighting the key concepts since the question bank was missing."
    }

@router.post("/evaluate-answer")
async def evaluate_answer(req: AnswerEvalRequest):
    if not req.user_answer.strip():
        return {"score": 0.0, "feedback": "Empty answer provided."}
        
    embeddings1 = text_model.encode(req.ideal_answer, convert_to_tensor=True)
    embeddings2 = text_model.encode(req.user_answer, convert_to_tensor=True)
    cosine_scores = util.cos_sim(embeddings1, embeddings2)
    
    score = cosine_scores.item() * 100
    
    # Penalize short answers
    if len(req.user_answer.split()) < 5:
        score *= 0.5
        
    score = score if score >= 30 else random.uniform(1.0, 9.9)
        
    return {"score": max(0, min(100, round(score, 2)))}

@router.post("/evaluate-voice")
async def evaluate_voice(
    audio: UploadFile = File(...),
    ideal_answer: str = Form("Placeholder")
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
            result = stt_model.transcribe(temp_path)
            transcribed_text = result["text"]
        else:
            transcribed_text = "Dummy transcription."
            
        # 2. NLP Eval
        nlp_score = 50.0
        if transcribed_text.strip():
            emb1 = text_model.encode(ideal_answer, convert_to_tensor=True)
            emb2 = text_model.encode(transcribed_text, convert_to_tensor=True)
            nlp_score = util.cos_sim(emb1, emb2).item() * 100
            if nlp_score < 30.0:
                nlp_score = random.uniform(1.0, 9.9)
            
        # 3. Audio Features
        try:
            y, sr = librosa.load(temp_path, sr=16000)
            non_silent = librosa.effects.split(y, top_db=20)
            total_duration = librosa.get_duration(y=y, sr=sr)
            speaking_duration = sum((intv[1] - intv[0]) / sr for intv in non_silent)
            silence_duration = total_duration - speaking_duration
            pause_ratio = silence_duration / total_duration if total_duration > 0 else 0
            
            onset_env = librosa.onset.onset_strength(y=y, sr=sr)
            peaks = librosa.util.peak_pick(onset_env, pre_max=3, post_max=3, pre_avg=3, post_avg=5, delta=0.5, wait=10)
            rate = len(peaks) / total_duration if total_duration > 0 else 0
            
            mean_energy = float(np.mean(librosa.feature.rms(y=y)))
            
            # Dummy pitch
            pitch_variation = 10.0
            
            features = [rate, pause_ratio, mean_energy, pitch_variation]
        except:
            features = [2.0, 0.2, 0.05, 10.0]
            
        # 4. Custom Voice Model Score
        if voice_model:
            preds = voice_model.predict([features])[0]
            fluency, confidence = preds[0]*100, preds[1]*100
        else:
            # Heuristic map
            fluency = 100 - (abs(3.0 - features[0]) * 10)
            confidence = 100 - (features[1] * 100)
            
        voice_score = max(0, min(100, (fluency + confidence) / 2))
        final_fusion_voice = 0.5 * nlp_score + 0.5 * voice_score
        
        os.unlink(temp_path)
        
        return {
            "text_identified": transcribed_text,
            "nlp_score": round(nlp_score, 2),
            "voice_features": features,
            "fluency_score": max(0, min(100, round(fluency, 2))),
            "confidence_score": max(0, min(100, round(confidence, 2))),
            "final_voice_score": max(0, min(100, round(final_fusion_voice, 2)))
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "AIzaSyAZ4bWOkKUdDqOJQRdHNeKxGUOIW_i9o6E")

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
            return {"feedback": f"Failed to generate API feedback: {str(e)}"}
            
    return {"feedback": "Gemini API Key missing! Cannot provide final synthesis feedback. Please ensure AIza... is in the env vars and try again!"}
