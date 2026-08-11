import torch
from transformers import pipeline

class STTModel:
    def __init__(self, model_name: str = "openai/whisper-small"):
        self.model_name = model_name
        self.device = 0 if torch.cuda.is_available() else -1
        print(f"[STTModel] Loading Whisper model '{self.model_name}' on device={self.device}...")
        self.pipe = pipeline(
            "automatic-speech-recognition",
            model=self.model_name,
            device=self.device
        )
        print("[STTModel] Loaded successfully.")

    def transcribe(self, audio_path: str) -> str:
        """Transcribe speech in an audio file to text."""
        import soundfile as sf
        try:
            data, samplerate = sf.read(audio_path)
            if len(data.shape) > 1:
                data = data.mean(axis=1) # Convert stereo to mono
            result = self.pipe({"array": data, "sampling_rate": samplerate}, return_timestamps=True)
        except Exception as e:
            print(f"[STTModel] soundfile read fallback to direct pipeline: {e}")
            result = self.pipe(audio_path, return_timestamps=True)
            
        if isinstance(result, dict) and "text" in result:
            return result["text"].strip()
        return str(result).strip()

_stt_instance = None

def get_stt_model() -> STTModel:
    global _stt_instance
    if _stt_instance is None:
        _stt_instance = STTModel()
    return _stt_instance
