"""
Quick test script — run this FIRST, before building anything else.
Goal: confirm both models produce sensible output on a real (or self-recorded) clip.

Setup:
    pip install transformers torch torchaudio soundfile

Usage:
    python test_models.py path/to/your_clip.wav
"""

import sys
from transformers import pipeline

def test_stt(audio_path):
    print("\n--- Speech-to-Text (Whisper) ---")
    stt = pipeline("automatic-speech-recognition", model="openai/whisper-small")
    result = stt(audio_path)
    print("Transcript:", result["text"])
    return result["text"]

def test_ser(audio_path):
    print("\n--- Speech Emotion Recognition ---")
    ser = pipeline(
        "audio-classification",
        model="ehcalabres/wav2vec2-lg-xlsr-en-speech-emotion-recognition"
    )
    result = ser(audio_path)
    print("Emotion predictions (sorted by confidence):")
    for r in result:
        print(f"  {r['label']}: {r['score']:.3f}")
    return result

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python test_models.py path/to/clip.wav")
        sys.exit(1)

    audio_path = sys.argv[1]

    transcript = test_stt(audio_path)
    emotions = test_ser(audio_path)

    print("\n--- Quick sanity check ---")
    print("Does the transcript look right? Does the top emotion label match")
    print("what the clip actually sounds like to you? If not, note it —")
    print("that's exactly the kind of gap you want to catch on day 1, not")
    print("the night before submission.")
