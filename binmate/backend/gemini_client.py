"""Thin client for the Gemini API (image understanding via generateContent).

Holds no UI logic — given image bytes, it asks Gemini to classify the item and
returns a parsed dict matching ``bbmp_rules.RESPONSE_SCHEMA``.

Docs: https://ai.google.dev/gemini-api/docs/image-understanding
"""

from __future__ import annotations

import base64
import json
import os
import sys
from pathlib import Path

import requests

# Make the sibling `rules` package importable whether run as a module or script.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from rules.bbmp_rules import RESPONSE_SCHEMA, build_prompt  # noqa: E402

GEMINI_ENDPOINT = (
    "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
)

# Default to a widely-available Flash model. Override with the current model
# string (e.g. a newer Gemini 3.x Flash) via the GEMINI_MODEL env var.
DEFAULT_MODEL = "gemini-2.5-flash"


class GeminiError(RuntimeError):
    """Raised when the Gemini API call fails or returns something unusable."""


def _api_key() -> str:
    key = os.environ.get("GEMINI_API_KEY")
    if not key:
        raise GeminiError(
            "GEMINI_API_KEY is not set. Get a free key from Google AI Studio "
            "(https://aistudio.google.com/apikey) and put it in your .env file."
        )
    return key


def classify_waste(image_bytes: bytes, mime_type: str = "image/jpeg") -> dict:
    """Classify a single waste item from image bytes.

    Returns a dict with keys: item, category, bin_color, reason,
    disposal_tip, confidence.
    """
    model = os.environ.get("GEMINI_MODEL", DEFAULT_MODEL)
    url = GEMINI_ENDPOINT.format(model=model)

    payload = {
        "contents": [
            {
                "parts": [
                    {"text": build_prompt()},
                    {
                        "inline_data": {
                            "mime_type": mime_type,
                            "data": base64.b64encode(image_bytes).decode("utf-8"),
                        }
                    },
                ]
            }
        ],
        "generationConfig": {
            "responseMimeType": "application/json",
            "responseSchema": RESPONSE_SCHEMA,
            "temperature": 0.2,
        },
    }

    headers = {
        "Content-Type": "application/json",
        "x-goog-api-key": _api_key(),
    }

    try:
        resp = requests.post(url, headers=headers, json=payload, timeout=30)
    except requests.RequestException as exc:  # network-level failure
        raise GeminiError(f"Could not reach the Gemini API: {exc}") from exc

    if resp.status_code != 200:
        # Surface Gemini's own error text — usually explains a bad model name
        # or key clearly.
        raise GeminiError(
            f"Gemini API returned {resp.status_code}: {resp.text[:400]}"
        )

    data = resp.json()
    try:
        text = data["candidates"][0]["content"]["parts"][0]["text"]
        return json.loads(text)
    except (KeyError, IndexError, json.JSONDecodeError) as exc:
        raise GeminiError(
            f"Unexpected response from Gemini: {json.dumps(data)[:400]}"
        ) from exc
