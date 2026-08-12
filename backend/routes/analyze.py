import os
import tempfile
import urllib.request
import json
import pandas as pd
from typing import Optional
from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from backend.models.stt import get_stt_model
from backend.models.emotion import get_emotion_model
from backend.models.sentiment import get_sentiment_model

router = APIRouter()

DATA_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "sample_laptimes.csv")

DRIVER_MAP = {
    "VER": 1,
    "HAM": 44,
    "NOR": 4,
    "LEC": 16,
    "SAI": 55,
    "PER": 11,
    "RUS": 63,
    "ALO": 14
}

def load_lap_data():
    if os.path.exists(DATA_PATH):
        return pd.read_csv(DATA_PATH)
    return pd.DataFrame()

def fetch_openf1_laps(driver_code: str, session_key: int = 9157) -> list:
    driver_number = DRIVER_MAP.get(driver_code.upper(), 1)
    url = f"https://api.openf1.org/v1/laps?session_key={session_key}&driver_number={driver_number}"
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=4) as response:
            raw_data = json.loads(response.read().decode())
            laps = []
            for item in raw_data:
                duration = item.get("lap_duration")
                if duration is None:
                    continue
                laps.append({
                    "driver": driver_code.upper(),
                    "lap": int(item.get("lap_number")),
                    "time": round(float(duration), 3),
                    "sector1": round(float(item.get("duration_sector_1") or 0), 3),
                    "sector2": round(float(item.get("duration_sector_2") or 0), 3),
                    "sector3": round(float(item.get("duration_sector_3") or 0), 3),
                    "speed_st": int(item.get("st_speed") or item.get("i1_speed") or 0)
                })
            laps.sort(key=lambda x: x["lap"])
            return laps
    except Exception as e:
        print(f"[OpenF1] Error fetching laps for {driver_code}: {e}. Using local CSV fallback.")
        return []

@router.get("/laptimes/{driver}")
async def get_laptimes(driver: str):
    # Try fetching real-time data from OpenF1 first
    laps = fetch_openf1_laps(driver)
    if laps:
        times = [l["time"] for l in laps]
        avg_time = round(sum(times) / len(times), 2)
        min_time = round(min(times), 2)
        max_time = round(max(times), 2)
        return {
            "driver": driver.upper(),
            "source": "OpenF1 API (Live)",
            "total_laps": len(laps),
            "average_lap_time": avg_time,
            "fastest_lap_time": min_time,
            "slowest_lap_time": max_time,
            "laps": laps
        }

    # Fallback to local CSV
    df = load_lap_data()
    if df.empty:
        raise HTTPException(status_code=404, detail="Lap data not found")
    
    driver_df = df[df["driver"].str.upper() == driver.upper()]
    if driver_df.empty:
        driver_df = df # Fallback to default driver data
        
    csv_laps = driver_df.to_dict(orient="records")
    avg_time = round(float(driver_df["time"].mean()), 2)
    min_time = round(float(driver_df["time"].min()), 2)
    max_time = round(float(driver_df["time"].max()), 2)

    return {
        "driver": driver.upper(),
        "source": "Local Baseline CSV",
        "total_laps": len(csv_laps),
        "average_lap_time": avg_time,
        "fastest_lap_time": min_time,
        "slowest_lap_time": max_time,
        "laps": csv_laps
    }

@router.get("/radio/{driver}")
async def get_team_radio(driver: str):
    driver_number = DRIVER_MAP.get(driver.upper(), 1)
    url = f"https://api.openf1.org/v1/team_radio?session_key=9157&driver_number={driver_number}"
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=4) as response:
            raw_data = json.loads(response.read().decode())
            recordings = []
            for item in raw_data:
                rec_url = item.get("recording_url")
                if rec_url:
                    recordings.append({
                        "driver": driver.upper(),
                        "date": item.get("date"),
                        "recording_url": rec_url
                    })
            return recordings
    except Exception as e:
        print(f"[OpenF1] Error fetching radio for {driver}: {e}")
        return []

@router.post("/analyze")
async def analyze_audio(
    audio_file: Optional[UploadFile] = File(None),
    recording_url: Optional[str] = Form(None),
    lap_number: Optional[int] = Form(34),
    driver: Optional[str] = Form("VER")
):
    if not audio_file and not recording_url:
        raise HTTPException(status_code=400, detail="Provide either audio_file or recording_url.")

    temp_path = None
    try:
        if audio_file:
            # Save audio temporarily
            ext = os.path.splitext(audio_file.filename)[1] or ".wav"
            with tempfile.NamedTemporaryFile(delete=False, suffix=ext) as temp_file:
                content = await audio_file.read()
                temp_file.write(content)
                temp_path = temp_file.name
        else:
            # Download audio from F1 Live CDN
            ext = ".mp3"
            with tempfile.NamedTemporaryFile(delete=False, suffix=ext) as temp_file:
                req = urllib.request.Request(recording_url, headers={'User-Agent': 'Mozilla/5.0'})
                with urllib.request.urlopen(req, timeout=8) as response:
                    temp_file.write(response.read())
                temp_path = temp_file.name

        # Run STT & SER
        stt_model = get_stt_model()
        emotion_model = get_emotion_model()
        sentiment_model = get_sentiment_model()

        transcript = stt_model.transcribe(temp_path)
        emotion_res = emotion_model.detect_emotion(temp_path)

        # Run Text Sentiment Analysis
        sentiment_res = sentiment_model.analyze_sentiment(transcript)

        # Context calculation from lap times
        laps = fetch_openf1_laps(driver)
        lap_context = {}
        if laps and lap_number:
            times = [l["time"] for l in laps]
            avg_lap = sum(times) / len(times)
            matching_lap = next((l for l in laps if l["lap"] == lap_number), None)
            
            if matching_lap:
                this_time = matching_lap["time"]
                delta = round(this_time - avg_lap, 2)
                lap_context = {
                    "lap_number": lap_number,
                    "this_lap_time": round(this_time, 2),
                    "driver_avg_lap_time": round(avg_lap, 2),
                    "delta_to_avg": delta,
                    "is_performance_dip": delta > 1.2,
                    "sector1": matching_lap.get("sector1", 0),
                    "sector2": matching_lap.get("sector2", 0),
                    "sector3": matching_lap.get("sector3", 0),
                    "top_speed": matching_lap.get("speed_st", 0)
                }
            else:
                lap_context = {
                    "lap_number": lap_number,
                    "this_lap_time": 92.4,
                    "driver_avg_lap_time": round(avg_lap, 2),
                    "delta_to_avg": round(92.4 - avg_lap, 2),
                    "is_performance_dip": True
                }
        else:
            # Fallback to local CSV
            df = load_lap_data()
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
                        "is_performance_dip": delta > 1.2,
                        "sector1": float(matching_lap.iloc[0].get("sector1", 0)),
                        "sector2": float(matching_lap.iloc[0].get("sector2", 0)),
                        "sector3": float(matching_lap.iloc[0].get("sector3", 0)),
                        "top_speed": float(matching_lap.iloc[0].get("speed_st", 0))
                    }

        return {
            "status": "success",
            "filename": audio_file.filename if audio_file else "CDN_Audio",
            "transcript": transcript or "(No audible speech detected)",
            "emotion": emotion_res,
            "text_sentiment": sentiment_res,
            "lap_number": lap_number,
            "lap_time_context": lap_context
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)
