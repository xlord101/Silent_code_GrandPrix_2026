import torch
from transformers import pipeline

class SentimentModel:
    def __init__(self, model_name: str = "distilbert-base-uncased-finetuned-sst-2-english"):
        self.model_name = model_name
        self.device = 0 if torch.cuda.is_available() else -1
        print(f"[SentimentModel] Loading Text Sentiment model '{self.model_name}' on device={self.device}...")
        self.pipe = pipeline(
            "sentiment-analysis",
            model=self.model_name,
            device=self.device
        )
        print("[SentimentModel] Loaded successfully.")

    def analyze_sentiment(self, text: str) -> dict:
        """Classify sentiment from text."""
        if not text or not text.strip():
            return {"label": "neutral", "score": 1.0}

        result = self.pipe(text[:512]) # Ensure we don't exceed max length
        if result and len(result) > 0:
            top = result[0]
            return {
                "label": top["label"].lower(),
                "score": round(float(top["score"]), 3)
            }
        return {"label": "neutral", "score": 1.0}

_sentiment_instance = None

def get_sentiment_model() -> SentimentModel:
    global _sentiment_instance
    if _sentiment_instance is None:
        _sentiment_instance = SentimentModel()
    return _sentiment_instance
