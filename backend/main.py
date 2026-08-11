import os
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from backend.routes import analyze
from backend.models.stt import get_stt_model
from backend.models.emotion import get_emotion_model

@asynccontextmanager
async def lifespan(app: FastAPI):
    print("=" * 60)
    print(" [SILENT CO-DRIVER] Warm loading AI models...")
    print("=" * 60)
    # Warm load models into GPU/RAM at startup to avoid per-request latency
    try:
        get_stt_model()
        get_emotion_model()
        print("[SILENT CO-DRIVER] All Hugging Face models ready.")
    except Exception as e:
        print(f"[SILENT CO-DRIVER] Model pre-warming warning: {e}. Models will load on-demand.")
    yield
    print("Shutting down Silent Co-Driver Engine.")

app = FastAPI(
    title="The Silent Co-Driver API",
    description="Driver Radio Stress & Telemetry Analysis Engine (Geek Room × SheBuilds AI Race Month)",
    version="1.0.0",
    lifespan=lifespan
)

# Enable CORS for development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes under /api
app.include_router(analyze.router, prefix="/api", tags=["Analysis"])

# Serve frontend static assets
FRONTEND_DIR = os.path.join(os.path.dirname(__file__), "..", "frontend")

if os.path.exists(FRONTEND_DIR):
    app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")

@app.get("/")
async def root():
    index_path = os.path.join(FRONTEND_DIR, "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path)
    return {
        "status": "online",
        "app": "The Silent Co-Driver API",
        "docs": "/docs"
    }

@app.get("/health")
async def health():
    return {"status": "ok", "version": "1.0.0"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.main:app", host="0.0.0.0", port=8000, reload=True)
