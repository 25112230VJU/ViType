from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse

app = FastAPI(title="ViType")

BASE_DIR = Path(__file__).resolve().parent.parent


@app.get("/")
def home():
    return FileResponse(BASE_DIR / "web" / "index.html")


@app.get("/api/health")
def health_check():
    return {"status": "ok", "message": "ViType is running"}