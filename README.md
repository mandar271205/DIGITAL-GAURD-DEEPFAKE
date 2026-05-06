# 🛡️ ShieldGuard — Advanced AI Fraud Defense System

> **"Empowering every Indian user with enterprise-grade AI protection against digital threats — 100% Free, 100% Real-Time, 100% Local."**

ShieldGuard is a comprehensive, real-time digital threat detection ecosystem designed to protect users from the most sophisticated modern scams, including Deepfakes, Phishing, UPI Fraud, and Live Voice Scams.

---

## 🚀 Key Features

### 📧 Phishing Email Detection
- **Model:** `BERT` (fine-tuned for phishing) — **99.54% Accuracy**
- **Mechanism:** Chrome Extension automatically scans Gmail content and provides instant risk banners.
- **Signals:** Detects urgency, domain spoofing, and credential requests.

### 🎭 Deepfake Vision (Image/Video)
- **Model:** `SigLIP2` (CPU Optimized) — **95%+ Accuracy**
- **Capabilities:** Analyzes face boundary blur, lighting inconsistencies, and GAN artifacts.
- **Output:** Provides a REAL/DEEPFAKE classification with technical explanations.

### 💸 UPI & QR Shield
- **SMS Analysis:** `DistilBERT` handles English & Hinglish scam messages (e.g., "OTP batao").
- **QR Guard:** `YOLOv8` detects sticker overlays and tampered QR codes.
- **Behavioral Scoring:** `XGBoost` identifies anomalous transaction patterns and risky UPI IDs.

### 📞 ShieldCall Live (Voice Scam Protection)
- **Tech:** `Whisper Tiny` (STT) + `DistilBERT` (NLP) via **WebSockets**.
- **Real-Time:** Continuous audio transcription and scam detection during calls.
- **Action:** Automatic call termination recommendations for high-risk scenarios (OTP theft, Digital Arrest).

---

## ⚡ Powered by NVIDIA NIM (New!)
We have recently integrated **NVIDIA Inference Microservices (NIM)** to take ShieldGuard's intelligence to the next level:
- **Main LLM (Llama 3.1 8B)**: Generates sophisticated, expert-level AI reasoning and safety guidance for every detected threat.
- **Content Safety (Llama 3.1 Nemoguard)**: Enterprise-grade guardrails to flag malicious or unsafe interactions.
- **RAG Embeddings (Llama Nemotron Embed)**: Highly accurate semantic search over our extensive database of known fraud patterns.

---

## 🛠️ Tech Stack
- **Backend:** FastAPI, Uvicorn, SQLite, aiosqlite, FFmpeg
- **Frontend:** React 18, TailwindCSS, Vite
- **AI/ML:** HuggingFace Transformers, OpenAI Whisper, XGBoost, YOLOv8, NVIDIA NIM
- **Extension:** Chrome Manifest V3
- **Mobile:** React Native (Android Background Service)

---

## 📦 Installation & Setup

### 1. Environment Configuration
Create a `.env` file in the root directory:
```env
# NVIDIA NIM API Keys (Optional but recommended)
MAIN_LLM_KEY=your_nvapi_key_here
NEMOTRON_SAFETY_KEY=your_nvapi_key_here

# App Config
API_PORT=8001
STT_MODEL=tiny
```

### 2. Backend Setup
```bash
pip install -r requirements.txt
pip install -r requirements-ml.txt # For local model inference
uvicorn backend.main:app --host 127.0.0.1 --port 8001 --reload
```

### 3. Frontend Setup
```bash
cd frontend/blockchain # Current working dir for frontend
npm install
npm run dev
```

---

## 📊 Model Performance (CPU Optimized)
| Feature | Model | Type | Latency |
|---|---|---|---|
| Phishing | BERT | Classification | < 0.8s |
| Deepfake | SigLIP2 | Vision-Language | 2-3s |
| SMS Fraud | DistilBERT | Classification | < 0.7s |
| Voice STT | Whisper | Seq2Seq | 1.5s/chunk |

---

## 📈 Impact
ShieldGuard bridges the gap between high-end security tools and the average user. By utilizing local-first models and free APIs, we ensure that privacy is maintained while providing top-tier protection against the rising tide of digital fraud in India.

---
*Built for the JIT Digital Guard Hackathon.*
