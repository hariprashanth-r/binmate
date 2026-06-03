# 🗑️ BinMate — *Which bin?* for Bengaluru

A mobile-first web app that tells you **which BBMP waste bin** an item belongs
in. Point your phone at any piece of waste — a chip packet, a banana peel, an
old battery — and BinMate identifies it and tells you the correct category, bin
colour, and how to dispose of it under Bengaluru's source-segregation rules.

Built for the **Gen AI Academy APAC** builder program.

---

## The local problem

Bengaluru (BBMP) mandates that households segregate waste at source into wet,
dry, sanitary, and hazardous streams. Mixed waste can be **refused at
collection**, and non-compliance carries fines from a few hundred rupees up to
₹25,000 for bulk generators. But the rules genuinely confuse people — *is a
tetra pack dry or wet? where does a used battery go?* — and that confusion is a
big reason segregation targets keep slipping.

BinMate removes the guesswork with a single photo.

## How it works

```
  📷 photo of an item
        │
        ▼
  FastAPI backend  ──►  Gemini API (multimodal image understanding)
        │                 prompt = BBMP rules + the image
        ▼                 returns structured JSON
  { category, bin_color, reason, disposal_tip, confidence }
        │
        ▼
  📱 result card on your phone
```

1. The frontend captures a photo and sends it to the backend.
2. The backend calls the **Gemini API** with the image plus a prompt that
   contains the BBMP category rules, and requests a **structured JSON** answer
   (using Gemini's response-schema feature).
3. The result is rendered as a colour-coded "put it in the … bin" card.

The API key stays on the server — the browser never sees it.

## Google AI tools used

- **Gemini API — multimodal image understanding.** Gemini classifies the item
  straight from the photo via the `generateContent` endpoint, with no custom
  vision model to train. ([docs](https://ai.google.dev/gemini-api/docs/image-understanding))
- **Gemini structured output.** A response schema forces the model to return
  clean, typed JSON, so the app never has to parse free text.
- A free developer key comes from **Google AI Studio**. The same code runs
  against **Vertex AI** if you want to deploy on Google Cloud.

> **Why Gemini for this?** The whole product is "look at a thing, reason about
> which local rule applies." That's exactly a multimodal vision + reasoning
> task, and Gemini does it zero-shot — no training data, no labelling, no model
> hosting. That let a single builder ship a working app in a weekend.

## Run it locally

> Requires Python 3.9+.

```bash
# 1. Install
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# 2. Add your key
cp .env.example .env
#   then edit .env and paste your Gemini key from
#   https://aistudio.google.com/apikey

# 3. Run
uvicorn backend.app:app --reload
```

Open **http://localhost:8000** on your laptop, or on your phone (use your
machine's local IP, e.g. `http://192.168.x.x:8000`) to use the camera.

## Project layout

```
binmate/
├── backend/
│   ├── app.py            # FastAPI: serves the page + /api/classify
│   └── gemini_client.py  # calls the Gemini API, returns structured JSON
├── frontend/
│   └── index.html        # mobile-first camera UI (single file)
├── rules/
│   └── bbmp_rules.py     # BBMP categories + the grounding prompt + JSON schema
├── .env.example
└── requirements.txt
```

To tweak the rules or add a category, edit `rules/bbmp_rules.py` — no other code
changes needed.

## Notes & honest limitations

- It's **decision support, not the law.** The footer reminds users to confirm
  with their local collector. Always keep a human in the loop for edge cases.
- The default model is `gemini-2.5-flash`; set `GEMINI_MODEL` in `.env` to the
  current Flash model shown in Google AI Studio for the latest quality/cost.
- The BBMP categories are simplified to the four buckets a household actually
  needs; the official bye-laws define more granular streams.

## Possible next steps

Voice input, a "nearest dry-waste collection centre" lookup, offline caching of
common items, and a multilingual mode (Kannada/Hindi).

## License

MIT — see [LICENSE](LICENSE). Replace `[Your Name]` before publishing.
