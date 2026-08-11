import os
import torch
import numpy as np
import soundfile as sf
from torch.utils.data import Dataset
from transformers import (
    AutoFeatureExtractor, 
    AutoModelForAudioClassification, 
    TrainingArguments, 
    Trainer
)

# Label mappings for motorsport stress classification
LABEL_MAP = {
    "calm": 0,
    "stressed": 1,
    "tired": 2
}
NUM_LABELS = len(LABEL_MAP)

class F1RadioEmotionDataset(Dataset):
    """
    Custom PyTorch Dataset for loading and processing driver radio audio clips.
    Bypasses ffmpeg by using soundfile to decode audio signals natively.
    """
    def __init__(self, audio_paths, labels, extractor_name="ehcalabres/wav2vec2-lg-xlsr-en-speech-emotion-recognition"):
        self.audio_paths = audio_paths
        self.labels = labels
        self.feature_extractor = AutoFeatureExtractor.from_pretrained(extractor_name)

    def __len__(self):
        return len(self.audio_paths)

    def __getitem__(self, idx):
        path = self.audio_paths[idx]
        label = self.labels[idx]
        
        try:
            # Read audio file natively
            data, samplerate = sf.read(path)
            if len(data.shape) > 1:
                data = data.mean(axis=1) # Convert to mono
                
            # Wav2Vec2 expects 16kHz sampling rate
            if samplerate != 16000:
                # Basic linear interpolation for resampling
                duration_sec = len(data) / samplerate
                num_samples = int(duration_sec * 16000)
                xp = np.linspace(0, duration_sec, len(data))
                x = np.linspace(0, duration_sec, num_samples)
                data = np.interp(x, xp, data)
        except Exception as e:
            print(f"[Dataset Warning] Failed to read {path}: {e}. Generating silent fallback.")
            data = np.zeros(16000 * 3, dtype=np.float32)

        # Feature extraction (normalize, pad/truncate to 3 seconds max)
        inputs = self.feature_extractor(
            data, 
            sampling_rate=16000, 
            max_length=16000 * 3,
            truncation=True, 
            padding="max_length",
            return_tensors="pt"
        )
        
        # Flatten dictionary values
        item = {key: val.squeeze(0) for key, val in inputs.items()}
        item["labels"] = torch.tensor(label, dtype=torch.long)
        return item

def generate_mock_dataset(dataset_dir="dataset"):
    """
    Creates a folder with mock wave files if no real dataset is present.
    This guarantees that the fine-tuning script can be run and tested immediately.
    """
    os.makedirs(dataset_dir, exist_ok=True)
    audio_paths = []
    labels = []
    
    # 6 mock samples (2 Calm, 2 Stressed, 2 Tired)
    mock_samples = [
        ("calm_clip1.wav", 220.0, "calm"),
        ("calm_clip2.wav", 240.0, "calm"),
        ("stressed_clip1.wav", 580.0, "stressed"),
        ("stressed_clip2.wav", 600.0, "stressed"),
        ("tired_clip1.wav", 330.0, "tired"),
        ("tired_clip2.wav", 350.0, "tired"),
    ]
    
    sample_rate = 16000
    duration = 2.0
    num_samples = int(sample_rate * duration)
    
    for filename, freq, label_str in mock_samples:
        file_path = os.path.join(dataset_dir, filename)
        audio_paths.append(file_path)
        labels.append(LABEL_MAP[label_str])
        
        # If file does not exist, write synthetic wave data
        if not os.path.exists(file_path):
            t = np.linspace(0, duration, num_samples, endpoint=False)
            data = np.sin(2 * np.pi * freq * t) * 0.5
            sf.write(file_path, data, sample_rate)
            
    return audio_paths, labels

def main():
    print("=" * 65)
    print(" [ML PIPELINE] DRIVER SPEECH EMOTION MODEL FINE-TUNING ")
    print("=" * 65)

    # 1. Prepare dataset
    print("\n[Step 1/4] Preparing driver radio training dataset...")
    audio_paths, labels = generate_mock_dataset("dataset")
    print(f"Loaded {len(audio_paths)} training samples from ./dataset.")

    train_dataset = F1RadioEmotionDataset(audio_paths, labels)

    # 2. Load model classification checkpoint
    model_name = "ehcalabres/wav2vec2-lg-xlsr-en-speech-emotion-recognition"
    print(f"\n[Step 2/4] Loading Hugging Face Wav2Vec2 base model '{model_name}'...")
    
    # Load model with custom classification head for Calm/Stressed/Tired
    model = AutoModelForAudioClassification.from_pretrained(
        model_name,
        num_labels=NUM_LABELS,
        ignore_mismatched_sizes=True # Re-initializes classification head
    )

    # 3. Setup Hugging Face Trainer arguments
    print("\n[Step 3/4] Configuring training arguments and hyperparameters...")
    training_args = TrainingArguments(
        output_dir="./fine_tuned_ser_model",
        num_train_epochs=3,                  # Short epochs for demo/validation
        per_device_train_batch_size=2,       # Small batch size to avoid GPU OOM
        logging_steps=1,
        learning_rate=3e-5,                  # Standard learning rate for fine-tuning
        weight_decay=0.01,
        save_strategy="epoch",
        evaluation_strategy="no",            # Evaluate manually post-training
        use_cpu=True                         # CPU compatible default for local training
    )

    # Initialize Trainer
    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=train_dataset
    )

    # 4. Run model training
    print("\n[Step 4/4] Starting Wav2Vec2 classification head fine-tuning...")
    print("Training on local machine...")
    trainer.train()

    # Save fine-tuned model weights
    output_dir = "./fine_tuned_ser_model/final_checkpoint"
    trainer.save_model(output_dir)
    print(f"\n✅ Fine-tuning completed successfully!")
    print(f"Fine-tuned model weights saved to: {output_dir}")
    print("To use this model in the app, update emotion.py to load this path.")

if __name__ == "__main__":
    main()
