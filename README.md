# AI Interview Evaluation System V2

A complete end-to-end multi-modal AI Interview Evaluation System featuring continuous evaluation of candidate text responses, vocal delivery, and rigorous cheating/behavior metrics.

## 🚀 Architecture overview

This system features dual-answer modes (Voice / Text) tailored explicitly for **DSA** and **Aptitude** interviews, mapping real-time webcam data to terminate interview instances dynamically if repeated violations occur.

The system evaluates a candidate across multi-modal fusion vectors:
- **Technical Accuracy Check (50-80%)**: Fine-tuned PyTorch transformers score semantic answer matches.
- **Vocal Fluency Analytics (20%)**: Audio wave characteristics parsed by Random Forests. (Skipped for Text-only submissions).
- **Vision Tracking & Terminations (15-20%)**: Live websocket video limits instances of foul play. Two violations end the session!

## 📦 Core Libraries and Technologies Explained

This project leans heavily on cutting-edge machine learning and audio-visual libraries:

### Machine Learning & NLP

### Dataset Pipeline
We generated a finely balanced foundational training corpus consisting of exactly **1,000 Questions** (Specifically composed of 500 iterations mapped strictly to `Data Structures and Algorithms (DSA)` and 500 questions tailored for `Aptitude`). 
For each pair, the script computes an `ideal_answer` representing ground truth, against a varied `user_answer`, generating a simulated score [0-1]. During real live interviews, the model uses this relationship template to extract the candidate's answer and matches it semantically to the LLM's ideal answer. Higher overlaps correlate with higher scores.

1. **`sentence-transformers` & `torch` (PyTorch)**
   - *Why?* To perform mathematical Cosine Similarity equations (`cos(A,B)`). We load the `all-MiniLM-L6-v2` transformer to embed the AI's "ideal" answer and the user's actual answer into vectors, grading their semantic proximity from 0.0 to 100.
2. **`openai-whisper`**
   - *Why?* Whisper is a powerful sequence-to-sequence model used as the system's Speech-To-Text (STT) layer. It aggressively transcribes the `.wav` audio captured by the React frontend into actionable text.
3. **`librosa`**
   - *Why?* Music and audio analysis. Used to extract the speech rate (syllables), pitch variance, vocal energy (RMS), and pause durations directly from audio buffers, constructing our cadence features.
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
