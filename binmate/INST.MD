# Running BinMate in VS Code

A step-by-step guide to run BinMate locally. Written for **Windows**, with notes
for macOS/Linux where the commands differ.

## Prerequisites

- [Python 3.9+](https://www.python.org/downloads/) — during install, tick
  **"Add Python to PATH."** (On Windows it may be available as `py`.)
- [VS Code](https://code.visualstudio.com/) with the **Python** extension.
- A free **Gemini API key** from [Google AI Studio](https://aistudio.google.com/apikey).

## 1. Open the project

In VS Code: **File → Open Folder…** and select the `binmate` folder — the one
that directly contains `backend`, `frontend`, and `rules`.

## 2. Open the terminal

**Terminal → New Terminal** (or `` Ctrl+` ``). It opens at the project folder.

## 3. Create a virtual environment

```powershell
py -m venv .venv
```

> If `py` isn't found, try `python -m venv .venv`.

## 4. Activate it

**PowerShell** (VS Code default):
```powershell
.\.venv\Scripts\Activate.ps1
```

If you get *"running scripts is disabled on this system,"* run this once, then
activate again:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

**Git Bash:**
```bash
source .venv/Scripts/activate
```

**macOS / Linux:**
```bash
source .venv/bin/activate
```

You're in when you see `(.venv)` at the start of the prompt.

## 5. Install dependencies

```powershell
pip install -r requirements.txt
```

## 6. Add your API key

Copy the example env file:
```powershell
copy .env.example .env          # PowerShell
# cp .env.example .env          # Git Bash / macOS / Linux
```

Open `.env` in VS Code and paste your key:
```
GEMINI_API_KEY=AIza...your-key...
GEMINI_MODEL=gemini-2.5-flash
```
Save the file. (`.env` is git-ignored, so your key never gets committed.)

## 7. Run the app

```powershell
uvicorn backend.app:app --reload
```

Ctrl+click the `http://127.0.0.1:8000` link it prints, or open it in your
browser. Upload a photo of any item and tap **Check the bin**.

Stop the server with `Ctrl+C`.

## 8. (Optional) Test on your phone — for the camera

The camera input only works on a phone. Run the server so it's reachable on
your network:
```powershell
uvicorn backend.app:app --host 0.0.0.0 --port 8000
```
Find your computer's local IP with `ipconfig` (look for "IPv4 Address", e.g.
`192.168.1.7`), connect your phone to the **same Wi-Fi**, and open
`http://192.168.1.7:8000` on the phone. If it won't connect, allow Python
through Windows Firewall.

## Troubleshooting

| Problem | Fix |
|---|---|
| `'uvicorn' is not recognized` | The venv isn't active — no `(.venv)` in the prompt. Redo step 4. |
| `No such file: requirements.txt` | You're in the wrong folder. `cd` into the folder that contains `backend`/`frontend`/`rules`. |
| 502 — *"GEMINI_API_KEY is not set"* | `.env` is missing, misnamed, or wasn't saved before starting. Fix it, stop with `Ctrl+C`, run again. |
| 404 about the model | Open Google AI Studio, copy the current Flash model name into `GEMINI_MODEL`, save, restart. |
| Scripts disabled (PowerShell) | Run the `Set-ExecutionPolicy` line in step 4. |