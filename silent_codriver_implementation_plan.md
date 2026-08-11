# Implementation Plan: The Silent Co-Driver

> This document is written to be handed directly to an IDE coding agent (Claude Code, Cursor, etc.) as full context. It contains architecture, file structure, API contracts, exact Hugging Face models to use, and checkpoint criteria for each phase. Build phase by phase, verify each checkpoint before moving to the next.

---

## 0. Project Summary (context for the agent)

Build a web app that takes a driver radio audio clip and produces:
1. A text transcript (speech-to-text)
2. A voice-based stress/mood label with confidence score (speech emotion recognition — analyzing the raw audio tone, NOT the transcript text)
3. A lap-time chart showing whether the stress label lines up with a lap-time dip

This is a hackathon MVP. Prioritize a working end-to-end pipeline over feature completeness. Solo developer, using AI coding assistance.

**Non-negotiable requirement:** must use at least one Hugging Face model/tool (satisfied via Whisper + the SER model below). Every "AI" step in this app should route through Hugging Face `transformers`, not a third-party paid API, unless explicitly noted as a fallback.

---

## 1. Tech Stack

- **Backend:** Python, FastAPI
- **AI/ML:** Hugging Face `transformers` (local inference, no external API key needed for MVP)
- **Frontend:** Plain HTML/CSS/JS served by FastAPI, OR a minimal React app — pick ONE, don't mix. Recommendation: plain HTML/CSS/JS for speed, since this is solo.
- **Charting:** Chart.js (CDN, no build step needed) if using plain HTML; Recharts if using React
- **Data:** Local sample lap-time CSV for MVP; `fastf1` Python package for stretch goal (real telemetry)
- **Audio handling:** `soundfile`, `torchaudio` (installed as deps of `transformers` audio pipelines)

---

## 2. Hugging Face Components (required — do not substitute without noting it)

| Purpose | Model | HF pipeline task | Notes |
|---|---|---|---|
| Speech-to-text | `openai/whisper-small` | `automatic-speech-recognition` | Fallback to `whisper-base` if `whisper-small` is too slow locally |
| Speech emotion recognition (PRIMARY signal) | `ehcalabres/wav2vec2-lg-xlsr-en-speech-emotion-recognition` | `audio-classification` | This model reads the raw audio waveform directly — pitch/tone/pace — not the transcript. This is the core differentiator of the project; do not skip or simplify this into text-sentiment only. |
| Text sentiment (secondary, optional stretch) | any small HF text classification model, e.g. `distilbert-base-uncased-finetuned-sst-2-english` | `sentiment-analysis` | Only add after core loop works. Used to flag mismatches between what's said and how it's said. |

Every team member on a real team would need an individual HF account per the hackathon rules — solo, so just ensure your own account exists and, if deploying, that a Space or model card credits Hugging Face appropriately in the README.

---

## 3. Repository Structure

```
silent-codriver/
├── backend/
│   ├── main.py                 # FastAPI app entrypoint
│   ├── models/
│   │   ├── stt.py              # Whisper wrapper
│   │   ├── emotion.py          # SER model wrapper
│   │   └── sentiment.py        # (stretch) text sentiment wrapper
│   ├── data/
│   │   └── sample_laptimes.csv # placeholder lap time data, driver/lap/time columns
│   ├── routes/
│   │   └── analyze.py          # POST /analyze endpoint
│   └── requirements.txt
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── app.js
├── test_clips/                 # your self-recorded / sourced test audio
├── test_models.py              # already built — model validation script
└── README.md
```

---

## 4. API Contract

### `POST /analyze`

**Request:** multipart/form-data
- `audio_file`: the uploaded `.wav`/`.mp3` clip
- `lap_number` (optional, int): which lap this clip corresponds to, for chart correlation

**Response:** JSON

```json
{
  "transcript": "Box this lap, box this lap, copy?",
  "emotion": {
    "label": "stressed",
    "confidence": 0.82,
    "all_scores": [
      {"label": "stressed", "score": 0.82},
      {"label": "calm", "score": 0.11},
      {"label": "tired", "score": 0.07}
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

### `GET /laptimes/{driver}`

Returns full lap-time series for chart rendering.

```json
{
  "driver": "VER",
  "laps": [
    {"lap": 1, "time": 88.2},
    {"lap": 2, "time": 88.5},
    {"lap": 34, "time": 92.4, "mood": "stressed"}
  ]
}
```

---

## 5. Implementation Phases & Checkpoints

### ✅ Phase 0 — Environment Setup
- [ ] Create repo with structure above
- [ ] `pip install fastapi uvicorn transformers torch torchaudio soundfile python-multipart`
- [ ] Confirm Python env runs `uvicorn backend.main:app --reload` with a placeholder `"hello world"` route

**Checkpoint:** server starts, `/` returns 200 OK.

---

### ✅ Phase 1 — Model Validation
- [ ] Run `test_models.py` (already built) against 3–5 test clips
- [ ] Confirm Whisper transcript is reasonably accurate
- [ ] Confirm SER model's top label is plausible against what the clip actually sounds like
- [ ] Note model load time — if too slow for live demo, consider caching model in memory at server startup (not per-request)

**Checkpoint:** you can point to specific clips and say "this correctly identified as stressed / calm."
**Do not proceed to Phase 2 until this checkpoint is genuinely met** — everything downstream depends on this working.

---

### ✅ Phase 2 — Backend Core
- [ ] `backend/models/stt.py`: wraps Whisper pipeline, exposes `transcribe(audio_path) -> str`
- [ ] `backend/models/emotion.py`: wraps SER pipeline, exposes `detect_emotion(audio_path) -> dict` matching the `emotion` shape in the API contract
- [ ] Load both models ONCE at app startup (not per-request) to avoid reload latency
- [ ] `backend/routes/analyze.py`: implements `POST /analyze` per the contract above
- [ ] `backend/data/sample_laptimes.csv`: create placeholder data — at least 20 laps, one driver, with a deliberate slow patch around laps 30–36 to demo against
- [ ] `GET /laptimes/{driver}` implemented, reading from the CSV

**Checkpoint:** `curl -F "audio_file=@test_clips/clip1.wav" http://localhost:8000/analyze` returns valid JSON matching the contract.

---

### ✅ Phase 3 — Frontend Core
- [ ] `index.html`: file upload input + "Analyze" button + results area
- [ ] `app.js`: on submit, POST to `/analyze`, render transcript + mood badge + confidence
- [ ] Lap-time chart (Chart.js): fetch `/laptimes/{driver}`, plot line chart, mark the analyzed lap with a distinct color/marker if mood is stressed/tired
- [ ] Basic styling — clean, not fancy. White/dark background, one accent color, readable typography. Polish is a judged criterion — don't skip this, but don't over-invest either.

**Checkpoint:** you can open the page, upload a real clip, and see transcript + mood + chart update — no manual API calls needed.

---

### ✅ Phase 4 — End-to-End Verification
- [ ] Test full flow with 3+ different clips (mix of calm/stressed if possible)
- [ ] Confirm chart correctly highlights the analyzed lap
- [ ] Fix any obvious UI/UX rough edges (loading state while model runs — this can take a few seconds, don't leave the UI looking frozen)
- [ ] Write a short README explaining what the tool does, the HF models used, and how to run it locally

**Checkpoint: this is your 50–70% milestone. Everything below is optional, time-permitting.**

---

### 🟡 Phase 5 — Stretch: Real Telemetry (optional)
- [ ] `pip install fastf1`
- [ ] Pull a real session: `fastf1.get_session(year, 'TrackName', 'R')`
- [ ] Extract per-lap telemetry (speed, throttle, brake) for one driver
- [ ] Add a second chart/overlay showing brake variance or throttle smoothness per lap
- [ ] Replace the placeholder CSV with this real data where feasible

**Checkpoint:** chart now shows real F1 telemetry, not sample data.

---

### 🟡 Phase 6 — Stretch: Text Sentiment Cross-Check (optional)
- [ ] `backend/models/sentiment.py`: wraps a small HF text sentiment model on the Whisper transcript
- [ ] In `/analyze` response, add a `text_sentiment` field
- [ ] In frontend, show a subtle flag if voice-tone and text-sentiment disagree (e.g., "⚠ tone suggests stress, words seem neutral")

**Checkpoint:** mismatch flag appears correctly on at least one test clip where you'd expect it.

---

### 🟢 Phase 7 — Polish & Demo Prep (do this regardless of how much stretch work got done)
- [ ] Clean up loading states, error handling (e.g., unsupported file type)
- [ ] Final UI pass — spacing, color, consistency
- [ ] Record screen-capture demo video showing the real working flow
- [ ] Write the "why this matters" narrative for the pitch (see Section 6 below)

---

## 6. Pitch Narrative Notes (for README / demo script, not code)

Use these as talking points, not verbatim — paraphrase in your own words:

- Real F1 engineers already do this manually: Verstappen's engineer Gianpiero Lambiase is known for managing and calming him through radio outbursts across his championship seasons; Hamilton's longtime engineer Peter Bonnington built a reputation for staying deliberately calm and steady no matter how heated Hamilton sounded.
- When it's missed, it costs real friction — Kimi Räikkönen's 2012 Abu Dhabi radio exchange is a well-known example of tone (not content) turning a routine instruction into a confrontation.
- This tool doesn't replace engineer judgment — it gives every engineer the same early signal that only the most experienced ones currently catch by ear.
- Voice is used (not just text) because tone carries stress signals that words alone miss — a driver can say "copy, copy" fast and clipped under pressure while the transcript reads completely neutral.
- Real driver biometric data (heart rate) isn't public — note this as future scope, framed as an accuracy improvement path, not a current limitation to apologize for.

---

## 7. Known Risks (flag early, don't discover late)

- SER model accuracy may vary on radio-quality/noisy audio vs clean speech — validate in Phase 1, not the night before submission.
- Model load time may be slow on first request — load once at startup, not per-request.
- Sourcing real radio audio can be harder than expected — have self-recorded backup clips ready.
- Don't let Phase 5/6 stretch work eat into Phase 7 polish time — a fully working, polished 70% beats an unfinished, rough 100%.
