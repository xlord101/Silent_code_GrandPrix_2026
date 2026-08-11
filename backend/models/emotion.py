import torch
from transformers import pipeline

LABEL_MAPPING = {
    "angry": "stressed",
    "fearful": "stressed",
    "sad": "tired",
    "disgust": "stressed",
    "neutral": "calm",
    "happy": "calm",
    "surprised": "stressed"
}

class EmotionModel:
    def __init__(self, model_name: str = "ehcalabres/wav2vec2-lg-xlsr-en-speech-emotion-recognition"):
        self.model_name = model_name
        self.device = 0 if torch.cuda.is_available() else -1
        print(f"[EmotionModel] Loading SER model '{self.model_name}' on device={self.device}...")
        self.pipe = pipeline(
            "audio-classification",
            model=self.model_name,
            device=self.device
        )
        print("[EmotionModel] Loaded successfully.")

    def detect_emotion(self, audio_path: str) -> dict:
        """Classify emotional state from audio signal tone & pitch."""
        import soundfile as sf
        try:
            data, samplerate = sf.read(audio_path)
            if len(data.shape) > 1:
                data = data.mean(axis=1) # Convert stereo to mono
            raw_results = self.pipe({"array": data, "sampling_rate": samplerate})
        except Exception as e:
            print(f"[EmotionModel] soundfile read fallback to direct pipeline: {e}")
            raw_results = self.pipe(audio_path)
        
        # Sort scores descending
        all_scores = []
        for r in raw_results:
            raw_label = r["label"].lower()
            mapped_label = LABEL_MAPPING.get(raw_label, raw_label)
            all_scores.append({
                "raw_label": raw_label,
                "label": mapped_label,
                "score": round(float(r["score"]), 3)
            })

        top = all_scores[0] if all_scores else {"label": "calm", "score": 0.0}

        return {
            "label": top["label"],
            "raw_label": top.get("raw_label", top["label"]),
            "confidence": top["score"],
            "all_scores": all_scores
        }

_emotion_instance = None

def get_emotion_model() -> EmotionModel:
    global _emotion_instance
    if _emotion_instance is None:
        _emotion_instance = EmotionModel()
    return _emotion_instance
