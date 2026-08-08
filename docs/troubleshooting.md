# Troubleshooting

Each issue below follows: **Problem → Why → Diagnostic command → Fix**

---

## Python not found

**Problem:** `python : The term 'python' is not recognized...`
**Why:** Python isn't installed, or isn't on PATH.
**Diagnostic:**
```powershell
python --version
py --version
```
**Fix:** Install Python 3.11+ from https://www.python.org/downloads/ and
check **"Add python.exe to PATH"** during install. Restart PowerShell after
installing. If `py` works but `python` doesn't, use `py` in place of `python`
in all commands below.

---

## Node not found

**Problem:** `node : The term 'node' is not recognized...`
**Why:** Node.js isn't installed, or isn't on PATH.
**Diagnostic:**
```powershell
node --version
```
**Fix:** Install Node.js LTS from https://nodejs.org/, restart PowerShell.

---

## npm not found

**Problem:** `npm : The term 'npm' is not recognized...`
**Why:** npm ships with Node.js — if Node works but npm doesn't, the install
is incomplete or PATH is stale.
**Diagnostic:**
```powershell
npm --version
where.exe npm
```
**Fix:** Reinstall Node.js LTS, restart PowerShell/VS Code fully (not just
the terminal tab).

---

## FFmpeg not found

**Problem:** `RenderError: ffmpeg not found on PATH` or
`ffmpeg : The term 'ffmpeg' is not recognized...`
**Why:** FFmpeg isn't installed or its `bin/` folder isn't on PATH.
**Diagnostic:**
```powershell
ffmpeg -version
```
**Fix:**
1. Download a build from https://www.gyan.dev/ffmpeg/builds/ (get the
   "release essentials" zip)
2. Extract it somewhere permanent, e.g. `C:\ffmpeg`
3. Add `C:\ffmpeg\bin` to your PATH: Windows Search → "Edit the system
   environment variables" → Environment Variables → under "User variables",
   select `Path` → Edit → New → paste `C:\ffmpeg\bin` → OK everywhere
4. Close and reopen PowerShell, re-run `ffmpeg -version`

---

## PowerShell execution policy blocks venv activation

**Problem:**
```
.\.venv\Scripts\Activate.ps1 : File ... cannot be loaded because running
scripts is disabled on this system.
```
**Why:** PowerShell's default execution policy blocks unsigned scripts.
**Diagnostic:**
```powershell
Get-ExecutionPolicy
```
**Fix:** Run PowerShell as your normal user (not admin needed) and allow
local scripts for your user only:
```powershell
Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
```
Then retry activation.

---

## Port 3000 occupied

**Problem:** `Error: listen EADDRINUSE: address already in use :::3000`
**Why:** Another process (often a previous `npm run dev`) is already using
port 3000.
**Diagnostic:**
```powershell
netstat -ano | findstr :3000
```
**Fix:** Note the PID in the last column, then:
```powershell
taskkill /PID <pid> /F
```
Or just run `npm run dev -- -p 3001` and open `localhost:3001` instead
(update `NEXT_PUBLIC_API_URL`-adjacent CORS origin in `backend/app/main.py`
if you do this long-term).

---

## Port 8000 occupied

**Problem:** `[Errno 10048] error while attempting to bind on address
('0.0.0.0', 8000)`
**Why:** Another process is using port 8000.
**Diagnostic:**
```powershell
netstat -ano | findstr :8000
```
**Fix:**
```powershell
taskkill /PID <pid> /F
```
Or run uvicorn on a different port: `uvicorn app.main:app --reload --port 8001`
(and update `NEXT_PUBLIC_API_URL` in `frontend/.env.local` to match).

---

## CORS errors in browser console

**Problem:** `Access to fetch at 'http://localhost:8000/...' from origin
'http://localhost:3000' has been blocked by CORS policy`
**Why:** The frontend origin doesn't match what's allowed in
`backend/app/main.py`'s `CORSMiddleware`, or the backend isn't running.
**Diagnostic:** Open `http://localhost:8000/health` directly in a browser —
if that fails, the backend isn't running at all.
**Fix:** Make sure the backend is running, and that you're accessing the
frontend at `http://localhost:3000` (not `127.0.0.1:3000` — CORS treats them
as different origins). If you changed ports, update the `allow_origins` list
in `backend/app/main.py`.

---

## Gemini API errors

See `docs/gemini.md` for the full list. Quick reference:
- **Not set** → edit `backend/.env`, restart backend
- **401 / invalid key** → regenerate key at https://aistudio.google.com/app/apikey
- **429 / quota** → wait, or switch `GEMINI_MODEL=gemini-1.5-flash`

---

## Pexels API errors

See `docs/pexels.md`. The pipeline auto-falls-back to placeholder images on
any Pexels failure, so a bad key won't block rendering — check the "media"
stage detail in the video page if images look wrong.

---

## YouTube OAuth errors

See `docs/youtube.md` for `redirect_uri_mismatch`, `invalid_client`,
`access_denied`, and quota errors in detail.

---

## SQLite database is locked

**Problem:** `sqlite3.OperationalError: database is locked`
**Why:** Two processes wrote to `backend/data.db` at the same time (rare with
a single dev server, but can happen if you have two uvicorn instances
running, or a DB browser tool has the file open).
**Diagnostic:**
```powershell
Get-Process | Where-Object { $_.Path -like "*python*" }
```
**Fix:** Close any DB browser/viewer tools that have `data.db` open, and make
sure only one `uvicorn` instance is running. Restart the backend.

---

## FFmpeg render errors (exit code 1)

**Problem:** Video render stage fails with `FFmpeg failed on scene N: ...`
**Why:** Usually a missing/corrupt scene image, or an FFmpeg build without
libx264.
**Diagnostic:** The failure reason on the video page includes the last part
of FFmpeg's stderr — read it, it's usually specific (e.g. "No such filter:
'zoompan'" means your FFmpeg build is too old/minimal).
**Fix:** Re-download the "essentials" or "full" build from
https://www.gyan.dev/ffmpeg/builds/ (not a minimal/static stripped build),
and re-add it to PATH. Then retry the render stage from the video's detail
page — earlier stages don't need to re-run.

---

## TTS errors

**Problem:** `No TTS engine available` in the video's "media" stage.
**Why:** Neither Piper nor eSpeak-NG is installed/on PATH.
**Diagnostic:**
```powershell
espeak-ng --version
```
**Fix (fastest path — eSpeak):**
1. Download the Windows installer from
   https://github.com/espeak-ng/espeak-ng/releases (look for the `.msi`)
2. Install it, restart PowerShell
3. Confirm with `espeak-ng --version`
4. Retry the "Generate Media" stage on the video's detail page

**Fix (better quality — Piper, optional):**
1. Download a Windows build from https://github.com/rhasspy/piper/releases
2. Download a voice model (`.onnx` + `.onnx.json`) from
   https://github.com/rhasspy/piper/blob/master/VOICES.md
3. Add the Piper folder to PATH, and set `PIPER_MODEL_PATH` in
   `backend/.env` to the full path of the `.onnx` file
4. Restart the backend

---

## Next.js build/dev errors

**Problem:** `Module not found: Can't resolve '@/lib/api'` or similar.
**Why:** `npm install` wasn't run, or you're not in the `frontend/` directory.
**Diagnostic:**
```powershell
cd frontend
Test-Path node_modules
```
**Fix:**
```powershell
cd frontend
npm install
npm run dev
```

---

## FastAPI import errors

**Problem:** `ModuleNotFoundError: No module named 'app'` when running
uvicorn or scripts.
**Why:** You're not in the `backend/` directory, or the venv isn't activated.
**Diagnostic:**
```powershell
Get-Location
python -c "import sys; print(sys.executable)"
```
**Fix:** Make sure the printed path points inside `backend\.venv\...`, and
that your current directory is `backend/`:
```powershell
cd backend
.\.venv\Scripts\Activate.ps1
uvicorn app.main:app --reload
```
