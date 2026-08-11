# 🏎️ The Silent Co-Driver

> **Reading Driver Stress from Radio Calls & Correlating Performance Dips**  
> *Geek Room × SheBuilds AI Race Month — GRAND PRIX Hackathon (Powered by Hugging Face)*

---

## 📌 Problem & Vision

During a race, race engineers focus intensely on real-time telemetry numbers and can easily miss subtle acoustic warning signs in a driver's voice (fatigue, panic, frustration). 

**The Silent Co-Driver** acts as an AI-powered early warning system. It analyzes team radio audio calls in real time to:
1. Generate an accurate text transcript of the radio call.
2. Perform **Speech Emotion Recognition (SER)** on the raw acoustic tone (pitch, tempo, vocal tension).
3. Correlate stress levels against lap-time performance to give engineers actionable early warning signals.

---

## 🛠️ Tech Stack & Hugging Face Models

* **Speech-to-Text (STT)**: [`openai/whisper-small`](https://huggingface.co/openai/whisper-small) via Hugging Face `transformers` pipeline.
* **Speech Emotion Recognition (SER)**: [`ehcalabres/wav2vec2-lg-xlsr-en-speech-emotion-recognition`](https://huggingface.co/ehcalabres/wav2vec2-lg-xlsr-en-speech-emotion-recognition) for raw voice tone classification (Stressed, Calm, Tired).
* **Backend Engine**: Python & FastAPI.
* **Frontend Dashboard**: Responsive dark-mode telemetry interface with Chart.js visualization.

---

## 🚀 Getting Started

### Prerequisites

* Python 3.9+
* PyTorch & Hugging Face `transformers`

### Installation

```bash
# Clone the repository
git clone https://github.com/your-username/silent-codriver.git
cd silent-codriver

# Install dependencies
pip install -r backend/requirements.txt
```

### Running the Application

```bash
# Launch FastAPI backend & serve frontend dashboard
uvicorn backend.main:app --reload --port 8000
```

Open `http://localhost:8000` in your browser.

---

## 📄 API Reference

### `POST /analyze`
Upload a driver radio clip (`.wav` or `.mp3`) with an optional `lap_number`.

**Response:**
```json
{
  "transcript": "Box this lap, tires are fading!",
  "emotion": {
    "label": "stressed",
    "confidence": 0.86,
    "all_scores": [
      {"label": "stressed", "score": 0.86},
      {"label": "calm", "score": 0.09},
      {"label": "tired", "score": 0.05}
    ]
  },
  "lap_number": 34,
  "lap_time_context": {
    "this_lap_time": 92.4,
    "driver_avg_lap_time": 89.1,
    "delta": 3.3
  }
}
```

---

## 📜 License

MIT License. Developed for the GRAND PRIX Hackathon.
