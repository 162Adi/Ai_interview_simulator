# AI Interview Evaluation System V2

A complete end-to-end multi-modal AI Interview Evaluation System featuring continuous evaluation of candidate text responses, vocal delivery, and rigorous cheating/behavior metrics.

## 🚀 Architecture overview

This system features dual-answer modes (Voice / Text) tailored explicitly for **DSA** and **Aptitude** interviews, mapping real-time webcam data to terminate interview instances dynamically if repeated violations occur.

The system evaluates a candidate across multi-modal fusion vectors integrating three precise components:

### 1. Technical Accuracy Check (Hybrid NLP Model)
- **Mathematical Cosine Vector Mapping:** Computes SBERT Cosine Similarity baseline mapping semantic relationships.
- **Formula:** `Base Score = cos(UserAnswerVector, IdealAnswerVector) * 10`
- **Rule Adjustments:** 
  - `Keyword Coverage = (Matched Keywords / Total Keywords)`
  - `Bonus = Keyword Coverage * 1.5`
  - `Final Tech Score = Base Score + Bonus - Length Penalties - Contradiction Deductions`

### 2. Vocal Fluency Analytics (DSP + Librosa)
The voice engine strips `.wav` binaries, strictly measuring audio peaks without relying on unexplainable LLMs.
- **Preprocessing:** Isolates non-silent sequences using decibel thresholds (`librosa.effects.split(top_db=20)`).
- **Core Feature Formulas:**
  - `Hesitation Ratio (HR) = Silence Duration / Total Audio Duration`
  - `Speaking Rate (SR) = Onset Peaks / Active Speaking Duration`
  - `Pitch Variance (PV) = Standard Deviation of Pitch Matrix (np.std)`
- **Rule-Based Fluency Formulation:**
  - `Fluency Score = 10.0 - (HR * 5) - (Filler Word Count * 0.5)`
  - `Confidence Score = 10.0 - Penalties(Loudness RMS < 0.02, Pitch Variance < 50)`
- *(Note: This module is dynamically bypassed for text-only workflows).*

### 3. Vision Tracking & Terminations (WebSocket Frame Machine)
Live behavior tracking operates a continuous deduction state machine scaling from `100`.
- **Deduction Matrix:**
  - `Multiface Detection -> Behavior Score -= 5`
  - `Cell Phone Detection -> Behavior Score -= 10`
  - `Eye Contact Absence (> 20 frames) -> Behavior Score -= 2`
- **Strike Algorithm:**
  - `Violation Frame Tracker = Accumulates continuous anomalous detections.`
  - `IF (Violation Frames > 10) -> Strike Count += 1`
  - `IF (Strike Count == 2) -> Trigger Interview Termination Protocol`

### Final Multi-Modal Score Fusion Matrix
*For Voice/Multimedia Responses:*
`Overall Fusion Matrix = (Technical AI Score * 0.5) + (Vocal Quality Score * 0.3) + (Vision Behavior Integrity * 0.2)`

*For Standard Text Typing Responses:*
`Overall Fusion Matrix = (Technical AI Score * 0.8) + (Vision Behavior Integrity * 0.2)`

## 📦 Core Libraries and Technologies Explained

This project leans heavily on cutting-edge machine learning and audio-visual libraries:

### Machine Learning & NLP

### Dataset Pipeline
We generated a finely balanced foundational training corpus consisting of exactly **1,000 Questions** (Specifically composed of 500 iterations mapped strictly to `Data Structures and Algorithms (DSA)` and 500 questions tailored for `Aptitude`). 
For each pair, the script computes an `ideal_answer` representing ground truth, against a varied `user_answer`, generating a simulated score [0-1]. During real live interviews, the model uses this relationship template to extract the candidate's answer and matches it semantically to the LLM's ideal answer. Higher overlaps correlate with higher scores.

1. **`sentence-transformers` & `torch` (PyTorch)**
   - *Why?* To perform mathematical Cosine Similarity equations (`cos(A,B)`). We load the `all-MiniLM-L6-v2` transformer to embed the AI's "ideal" answer and the user's actual answer into vectors, grading their semantic proximity from 0.0 to 100.
2. **`openai-whisper`**
   - *Why?* Whisper is a powerful sequence-to-sequence model used as the system's Speech-To-Text (STT) layer. It effectively extracts semantic words traversing audio signals. The parsed transcription is isolated and then thrown through the `SBERT` grading pipeline to evaluate vocabulary relevance simultaneously alongside the voice metrics.
3. **`librosa`**
   - *Why?* Music and audio analysis. Used to extract the speech rate (syllables), pitch variance, vocal energy (RMS), and pause durations directly from audio buffers. During preprocessing, it truncates silent intervals actively computing exact non-silent time differentials mapped against the `whisper` semantic extraction array length guaranteeing robust numerical extraction prior to model grading.
4. **`scikit-learn` (RandomForestRegressor)**
   - *Where and How?* Executed inside `training/train_voice_model.py`. The system builds multiple decision tree nodes relying exclusively on extracted numerical vectors. Instead of requiring massive deep learning matrices for audio, the random forest effectively classifies inputs from `librosa` (pitch frequencies, speech density matrices, pause ratios) preventing noise-gate vulnerabilities. The forest votes together to predict final `fluency_score` and `confidence_score` brackets mathematically avoiding computational overload while accurately grading human speech cadence.

### Vision Processing (Real-time WebSockets)
5. **`ultralytics` (YOLOv8)**
   - *Why?* YOLO (You Only Look Once) is an ultra-fast bounding box detection model. Within our FastApi websocket `routers/vision.py`, it decodes the base-64 image chunks array to locate exactly how many `person`s exist and flags if a `cell phone` makes an appearance.
6. **`mediapipe` (Face Mesh) & `opencv-python`**
   - *Why?* MediaPipe calculates facial geometries in real time. We use it to ensure the candidate is looking at the screen (Eye tracking proxy), while OpenCV translates the raw bytes into BGR formats required for CNN manipulation.

### Application Stack
7. **`fastapi` & `websockets` & `uvicorn`**
   - *Why?* A blazing fast ASYNC python backend that hosts both standard REST HTTP calls (for chunked uploading of voice and downloading of LLM scripts) and persistent connection streams for the webcam validation.
8. **React (`vite` build) & `vanilla css`**
   - *Why?* A pristine user dashboard bridging front-end recording logic natively wrapping `navigator.mediaDevices.getUserMedia`.

## 🛠 Setup Instructions

### 1. Backend & ML Setup
Clone the repository and install requirements:
```bash
pip install -r requirements.txt
```

To generate the offline training pipeline (Reads locally from `dsa.txt` bridging 1000 QA pairs without executing live API cost limits):
```bash
python training/dataset_loader.py --samples 1000
python training/train_text_model.py
python training/train_voice_model.py
```

To start the FastAPI Server:
```bash
cd backend
python -m uvicorn main:app --reload --port 8000
```

### 2. Frontend Setup
```bash
cd frontend
npm install
npm run dev
```

The system is fully resilient and prepared to process multimodal inputs seamlessly!

## ⚠️ API Quota Limitations & NLP Alternatives
The `interview-feedback` wrapper heavily leverages the Google Gemini APIs. Because evaluating extensive conversation logs consumes considerable active token brackets, you may eventually hit free-tier rate limits terminating generation wrappers in FastApi.
If your Gemini tokens become exhausted, consider hot-swapping `routers/interview.py` with these Top 3 AI API Alternatives:
1. **Groq API**: Offers blazing fast Llama3 API inferences ideal for instant feedback parsing with highly permissive developer rate tiers.
2. **Anthropic Claude (haiku)**: `claude-3-haiku` yields incredible coding logic context memory processing structured markdown exceptionally well against multi-turn DSA logs.
3. **OpenAI (`gpt-4o-mini`)**: The baseline gold standard for enterprise systems requiring stable structural API parsing with highly optimized token costing models.
