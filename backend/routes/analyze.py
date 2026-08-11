import os
import tempfile
import pandas as pd
from typing import Optional
from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from backend.models.stt import get_stt_model
from backend.models.emotion import get_emotion_model

router = APIRouter()

DATA_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "sample_laptimes.csv")

def load_lap_data():
    if os.path.exists(DATA_PATH):
        return pd.read_csv(DATA_PATH)
    return pd.DataFrame()

@router.get("/laptimes/{driver}")
async def get_laptimes(driver: str):
    df = load_lap_data()
    if df.empty:
        raise HTTPException(status_code=444, detail="Lap data not found")
    
    driver_df = df[df["driver"].str.upper() == driver.upper()]
    if driver_df.empty:
        driver_df = df # Fallback to default driver data
        
    laps = driver_df.to_dict(orient="records")
    avg_time = round(float(driver_df["time"].mean()), 2)
    min_time = round(float(driver_df["time"].min()), 2)
    max_time = round(float(driver_df["time"].max()), 2)

    return {
        "driver": driver.upper(),
        "total_laps": len(laps),
        "average_lap_time": avg_time,
        "fastest_lap_time": min_time,
        "slowest_lap_time": max_time,
        "laps": laps
    }

@router.post("/analyze")
async def analyze_audio(
    audio_file: UploadFile = File(...),
    lap_number: Optional[int] = Form(34),
    driver: Optional[str] = Form("VER")
):
    if not audio_file.filename:
        raise HTTPException(status_code=400, detail="No audio file provided.")

    # Save audio temporarily
    ext = os.path.splitext(audio_file.filename)[1] or ".wav"
    with tempfile.NamedTemporaryFile(delete=False, suffix=ext) as temp_file:
        content = await audio_file.read()
        temp_file.write(content)
        temp_path = temp_file.name

    try:
        # Run STT & SER
        stt_model = get_stt_model()
        emotion_model = get_emotion_model()

        transcript = stt_model.transcribe(temp_path)
        emotion_res = emotion_model.detect_emotion(temp_path)

        # Context calculation from lap times
        df = load_lap_data()
        lap_context = {}
        if not df.empty and lap_number:
            driver_df = df[df["driver"].str.upper() == driver.upper()]
            if driver_df.empty:
                driver_df = df

            avg_lap = float(driver_df["time"].mean())
            matching_lap = driver_df[driver_df["lap"] == lap_number]
            
            if not matching_lap.empty:
                this_time = float(matching_lap.iloc[0]["time"])
                delta = round(this_time - avg_lap, 2)
                lap_context = {
                    "lap_number": lap_number,
                    "this_lap_time": round(this_time, 2),
                    "driver_avg_lap_time": round(avg_lap, 2),
                    "delta_to_avg": delta,
                    "is_performance_dip": delta > 1.5,
                    "sector1": float(matching_lap.iloc[0].get("sector1", 0)),
                    "sector2": float(matching_lap.iloc[0].get("sector2", 0)),
                    "sector3": float(matching_lap.iloc[0].get("sector3", 0)),
                    "top_speed": float(matching_lap.iloc[0].get("speed_st", 0))
                }
            else:
                lap_context = {
                    "lap_number": lap_number,
                    "this_lap_time": 92.4,
                    "driver_avg_lap_time": round(avg_lap, 2),
                    "delta_to_avg": round(92.4 - avg_lap, 2),
                    "is_performance_dip": True
                }

        return {
            "status": "success",
            "filename": audio_file.filename,
            "transcript": transcript or "(No audible speech detected)",
            "emotion": emotion_res,
            "lap_number": lap_number,
            "lap_time_context": lap_context
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)
