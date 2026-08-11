import uvicorn
import os

if __name__ == "__main__":
    print("=" * 65)
    print(" 🏎️ THE SILENT CO-DRIVER — DRIVER STRESS & TELEMETRY ENGINE ")
    print(" Geek Room x SheBuilds AI Race Month | Powered by Hugging Face ")
    print("=" * 65)
    print("\nStarting server at http://localhost:8000...")
    print("Open http://localhost:8000 in your browser to access the dashboard.\n")
    
    uvicorn.run("backend.main:app", host="127.0.0.1", port=8000, reload=True)
