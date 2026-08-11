# The Silent Co-Driver — Full Project Plan

**Problem Statement 1** · Geek Room × SheBuilds AI Race Month · Powered by Hugging Face

---

## 1. The 100% Vision

Upload/select a driver radio clip → get a transcript, a voice-based stress/mood label, and a lap-time + telemetry view showing whether stress lines up with a performance dip — compared against that driver's own historical baseline at that track.

**One-line pitch for judges:** *"Race engineers already listen for stress in a driver's voice manually — Lambiase does it for Verstappen, Bonnington did it for Hamilton. We're giving every engineer that same early-warning signal, backed by both voice and telemetry evidence, not just gut feel."*

---

## 2. Priority Tiers

### 🔴 MUST-HAVE — this is your 50–70%, complete before first submission
- [ ] Audio upload/playback in frontend
- [ ] Whisper STT → readable transcript
- [ ] Audio-based SER model → stress/calm/tired label + confidence score
- [ ] Basic lap-time chart (static or sample data is fine)
- [ ] Mood label displayed next to the matching lap on the chart
- [ ] Backend API connecting all of the above end-to-end (no manual notebook steps)
- [ ] Deployed/runnable demo (even locally is fine, but should work live)

**This alone is a complete, judgeable product.** Everything below is what turns it from "good" into "stands out."

### 🟡 STRETCH — add after core works, before mentoring (14–15)
- [ ] Real FastF1/OpenF1 telemetry pulled for a real session (speed, throttle, brake)
- [ ] Text-based sentiment on the transcript, shown alongside the voice-tone label (flag mismatches)
- [ ] Braking/throttle variance overlay next to lap-time chart
- [ ] Timestamp-synced transcript (click a lap dip → jump to that radio line)

### 🟢 FUTURE SCOPE — mention in write-up only, do not build
- [ ] Historical per-driver, per-track baseline comparison ("braking is 2.3x this driver's norm at Turn 3 here")
- [ ] Real biometric integration (heart rate/HRV) — explicitly note this isn't public data; explain how it would improve precision if available
- [ ] Multi-driver / multi-language radio support

---

## 3. Architecture (recap)

```
Radio audio clip
   ├──► Whisper (HF)        ──► Transcript ──► (optional) text sentiment
   └──► SER model (HF)      ──► Stress/Calm/Tired label + confidence
                                        │
                        Backend combines: transcript + mood + lap/telemetry data
                                        │
                              Frontend dashboard:
                    player · transcript · mood badge · lap-time + telemetry chart
```

---

## 4. Tech Stack & Hugging Face Models

| Layer | Choice | Notes |
|---|---|---|
| STT | `openai/whisper-small` or `whisper-base` via `transformers` pipeline | Fast, solved problem — don't over-invest time here |
| Tone/SER | `ehcalabres/wav2vec2-lg-xlsr-en-speech-emotion-recognition` or `superb/wav2vec2-base-superb-er` | This is your core differentiator — spend most of your model-tuning time here |
| Text sentiment (stretch) | Any small HF sentiment/emotion text classifier | Secondary signal only |
| Backend | FastAPI or Flask | Serves transcript + labels + telemetry as JSON |
| Telemetry | `fastf1` (Python) or OpenF1 API | Real historical F1 data — OpenF1 also has real team radio from 2023+ |
| Frontend | React (or plain HTML/CSS/JS) | Prioritize clean and simple over feature-heavy — this is an explicit judging criterion |
| HF requirement | Every team member needs an individual HF account; project must use an HF model/dataset/Space | Already satisfied via Whisper + SER model |

---

## 5. Data Plan

- **Best option:** Pull real driver radio + matching telemetry from **OpenF1** (2023+ seasons) — gives you a genuinely real, paired dataset.
- **Backup:** If radio audio is hard to isolate cleanly, self-record short "calm vs stressed" test clips (teammates reading scripted radio-style lines) — lets you control ground truth and actually validate your SER model's accuracy, which is a good thing to show in your demo ("here's how we validated this").
- **Telemetry:** `fastf1` for speed/throttle/brake/gear per lap, any session 2018+.
- **Do not** fabricate or imply real driver biometric data — flag it as future scope only (see Section 2).

---

## 6. Timeline

### Phase 1 — Now → Submission (12th)
Goal: hit the 🔴 Must-Have list completely, end-to-end, connected.
- Day 1–2: Set up both HF models locally, test on a few sample clips, confirm output quality
- Day 2–3: Build backend API wiring audio → transcript + mood label → JSON response
- Day 3–4: Build frontend — upload/play, transcript display, mood badge, basic lap chart
- Final day: Connect frontend to backend fully, test end-to-end, fix rough edges

### Phase 2 — Submission → Mentoring (14–15)
Goal: take mentor feedback seriously, then layer in 🟡 Stretch items with remaining time.
- Add real FastF1/OpenF1 telemetry in place of sample data
- Add text-sentiment secondary signal + mismatch flagging
- Polish chart to overlay braking/throttle variance
- Adjust based on what mentors specifically flag — don't pre-guess, listen first

### Phase 3 — Final polish before qualifier deadline
- UI polish pass (this is an explicit stand-out criterion — don't skip it)
- Record demo video (see Section 7)
- Write up the research/motivation section (Räikkönen 2012, Lambiase/Verstappen, Bonnington/Hamilton, Gannon/Grosjean examples) as your "why this matters" narrative
- Rehearse a tight, clear verbal explanation of what it does, why, and how — clarity of presentation is explicitly called out as a judged factor

---

## 7. Demo Video

**Priority: show the real, working product first.** Judges evaluating a hackathon build respond far better to a genuine screen-recorded walkthrough (upload a clip → see transcript → see mood label → see it line up with lap time) than to a polished animated ad that doesn't show the actual tool working. Execution end-to-end is explicitly called out as a differentiator in the brief — your video is the proof of that.

**Recommended approach:**
1. Screen-record the real demo (OBS Studio or built-in screen recorder — free, no watermark)
2. Edit it in **CapCut** (free desktop app, exports without a watermark) — add captions, trim dead time, light music
3. Optional: a short animated intro (10–15 seconds max) before the real demo, made in **Canva** or **Powtoon** (both have free tiers with animated explainer templates) — just to frame the problem visually before cutting to the live product

Keep the whole thing tight — a 2–3 minute video that spends 80% of its time on the actual working tool will outperform a longer, flashier one that's mostly animation.

---

## 8. Known Risks / Bottlenecks

- **SER model accuracy on real F1 radio audio** (accents, background noise, radio compression) may be lower than on clean speech datasets — budget time to test on a few real/self-recorded clips early, not the night before.
- **Sourcing real radio audio** cleanly is the hardest data step — have the self-recorded backup ready so you're not blocked.
- **Scope creep on telemetry** — historical baseline comparison is genuinely impressive but easy to over-build. Timebox it; a simple deviation calculation beats an unfinished sophisticated one.
- **Frontend polish gets deprioritized under time pressure** — it's explicitly named as a differentiator in the brief, so protect time for it rather than treating it as an afterthought.
