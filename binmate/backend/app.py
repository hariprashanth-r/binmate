"""BinMate backend.

Serves the single-page frontend and exposes one endpoint, ``/api/classify``,
which proxies an uploaded image to the Gemini API. The API key lives only on
the server, never in the browser.

Run locally:
    uvicorn backend.app:app --reload
Then open http://localhost:8000
"""

from __future__ import annotations

import sys
from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import FileResponse, JSONResponse

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

# Load variables from a local .env file (GEMINI_API_KEY, GEMINI_MODEL) if present.
try:
    from dotenv import load_dotenv

    load_dotenv(ROOT / ".env")
except ImportError:  # python-dotenv is optional; env vars still work without it.
    pass

from backend.gemini_client import GeminiError, classify_waste  # noqa: E402

app = FastAPI(
    title="BinMate",
    description="Bengaluru waste-segregation assistant powered by the Gemini API.",
    version="0.1.0",
)

FRONTEND = ROOT / "frontend" / "index.html"
MAX_IMAGE_BYTES = 8 * 1024 * 1024  # 8 MB safety cap
ALLOWED_TYPES = {"image/jpeg", "image/png", "image/webp", "image/heic"}


@app.get("/")
def index() -> FileResponse:
    return FileResponse(FRONTEND)


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/api/classify")
async def classify(image: UploadFile = File(...)) -> JSONResponse:
    content_type = (image.content_type or "").lower()
    if content_type not in ALLOWED_TYPES:
        raise HTTPException(
            status_code=415,
            detail=f"Unsupported image type '{content_type}'. Use JPEG, PNG, or WebP.",
        )

    data = await image.read()
    if not data:
        raise HTTPException(status_code=400, detail="Empty image upload.")
    if len(data) > MAX_IMAGE_BYTES:
        raise HTTPException(status_code=413, detail="Image too large (max 8 MB).")

    try:
        result = classify_waste(data, mime_type=content_type)
    except GeminiError as exc:
        # 502: we reached our server fine, but the upstream model call failed.
        raise HTTPException(status_code=502, detail=str(exc)) from exc

    return JSONResponse(result)
