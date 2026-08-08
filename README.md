# 60-Second Tech Deep-Dives — Automation MVP

A faceless YouTube Shorts pipeline: discover trending tech topics → AI script
+ scene plan → stock images + narration + captions → FFmpeg render → preview
→ upload to YouTube as unlisted.

Built for a single-night MVP: Next.js dashboard + FastAPI backend + SQLite +
Gemini + Pexels + local TTS + FFmpeg. No Docker, no Postgres, no Redis — your
PC is the video worker.

---

## 0. Prerequisites

Check each of these in PowerShell. If any are missing, see
`docs/troubleshooting.md`.

```powershell
python --version    # 3.11+
node --version       # 18+
npm --version
git --version
ffmpeg -version
```

You'll also need, or will create during setup:
- A **Gemini API key** (free) — see `docs/gemini.md`
- A **Pexels API key** (free) — see `docs/pexels.md`
- A **YouTube OAuth client** (free, ~10 min setup) — see `docs/youtube.md`
- **eSpeak-NG** installed for narration (or Piper for better quality) — see
  `docs/troubleshooting.md` → "TTS errors"

---

## 1. Quick setup (automated)

From the project root:

```powershell
.\scripts\setup.ps1
```

This creates the backend venv, installs Python + Node dependencies, and
copies `.env.example` → `backend\.env` and
`frontend\.env.local.example` → `frontend\.env.local` if they don't exist yet.

**Then edit `backend\.env`** and replace every `PASTE_YOUR_...` /
`PASTE_A_...` placeholder with your real values (API keys, a random
`JWT_SECRET`, and an `ADMIN_PASSWORD` you choose). Never commit this file —
it's already in `.gitignore`.

Skip to [Section 4 — Create the admin user](#4-create-the-admin-user) once
that's done. (Manual step-by-step setup is below if you prefer not to use the
script, or if it fails partway.)

---

## 2. Manual backend setup

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Copy the env template and fill in real values:

```powershell
Copy-Item ..\.env.example .env
notepad .env
```

Required edits in `backend\.env`:
| Variable | Where to get it |
|---|---|
| `GEMINI_API_KEY` | https://aistudio.google.com/app/apikey — see `docs/gemini.md` |
| `PEXELS_API_KEY` | https://www.pexels.com/api/ — see `docs/pexels.md` |
| `YOUTUBE_CLIENT_ID` / `YOUTUBE_CLIENT_SECRET` | Google Cloud Console — see `docs/youtube.md` |
| `JWT_SECRET` | any random string — generate with `python -c "import secrets; print(secrets.token_hex(32))"` |
| `ADMIN_PASSWORD` | a password you choose for the dashboard login |

---

## 3. Manual frontend setup

```powershell
cd frontend
npm install
Copy-Item .env.local.example .env.local
```

`frontend\.env.local` defaults to pointing at `http://localhost:8000` — leave
it as-is unless you changed the backend port.

---

## 4. Create the admin user

```powershell
cd backend
.\.venv\Scripts\Activate.ps1
python create_admin.py
```

This creates one login (`ADMIN_USERNAME` / `ADMIN_PASSWORD` from `.env`,
default username `admin`). Re-run any time — it no-ops if the user already
exists.

---

## 5. Running locally

**Option A — one command:**
```powershell
.\scripts\run.ps1
```
This opens two PowerShell windows (backend + frontend) for you.

**Option B — manual, two terminals:**

Terminal 1 — backend:
```powershell
cd backend
.\.venv\Scripts\Activate.ps1
uvicorn app.main:app --reload
```

Terminal 2 — frontend:
```powershell
cd frontend
npm run dev
```

Once both are running:

```
Frontend:  http://localhost:3000
Backend:   http://localhost:8000
Swagger:   http://localhost:8000/docs
```

---

## 6. First 10-minute smoke test

1. Open http://localhost:3000 → redirected to `/login`
2. Log in with your admin username/password
3. Go to **Topics** → click **Discover Trending Topics** → wait for Gemini
   → verify ~10 topic cards appear
4. Click **Generate** on any topic card → you land on the video detail page
5. Click **Generate Script** → wait → script + scene plan + sources appear
6. Check the **Sources** section has real-looking links
7. Click **Generate Media** → wait → downloads scene images + synthesizes narration
8. Click **Render Video** → wait → an MP4 preview player appears
9. Press play on the preview — confirm audio, captions, and images are synced
10. Click **Upload (Unlisted)** → wait → a YouTube URL appears → click it to
    confirm the video is live (unlisted) on your channel

If all 10 steps work, the MVP is successful. Stop there — see rule #31 in the
original brief: don't add enterprise features tonight.

---

## Project structure

```text
tech-deep-dives/
├── README.md                 ← you are here
├── .env.example               ← copy to backend/.env
├── .gitignore
├── backend/
│   ├── app/
│   │   ├── main.py             FastAPI entrypoint
│   │   ├── config.py           env settings
│   │   ├── database.py         SQLAlchemy session
│   │   ├── models.py           User, Topic, Video, VideoScene, Asset, Job
│   │   ├── schemas.py          Pydantic request/response models
│   │   ├── api/                 route modules (auth, topics, videos, stats, youtube)
│   │   ├── auth/                 JWT + password hashing
│   │   ├── ai/                   Gemini service
│   │   ├── media/                Pexels, TTS, captions, FFmpeg renderer
│   │   ├── youtube/               OAuth + upload
│   │   ├── services/pipeline.py   orchestrates all stages
│   │   └── scheduler.py           APScheduler periodic discovery
│   ├── create_admin.py
│   ├── tests/
│   └── requirements.txt
├── frontend/
│   ├── app/                     Next.js App Router pages
│   ├── components/               UI components + app shell
│   ├── lib/                      API client + auth context
│   └── package.json
├── data/
│   ├── assets/  audio/  videos/  ← generated media lands here (gitignored)
├── scripts/
│   ├── setup.ps1
│   └── run.ps1
└── docs/
    ├── gemini.md
    ├── pexels.md
    ├── youtube.md
    └── troubleshooting.md
```

---

## Architecture (tonight's scope)

```text
Phone / Browser
       │
       ▼
Next.js Dashboard (localhost:3000)
       │
       ▼
FastAPI (localhost:8000) ── SQLite (backend/data.db)
       │
       ├── Gemini API (topics, scripts, scenes, sources, metadata)
       ├── Pexels API (stock images, falls back to placeholders)
       ├── Local TTS (eSpeak / Piper) → narration.wav
       ├── FFmpeg (local) → final.mp4
       └── YouTube Data API v3 (OAuth upload, unlisted by default)
```

No Kubernetes, Docker, Redis, Celery, Kafka, or Postgres — this machine is
the media worker. See `docs/` for how to move pieces to the cloud later.

---

## Automation (optional, off by default)

APScheduler runs topic discovery every `DISCOVERY_INTERVAL_HOURS` (default 4)
automatically while the backend is running, adding fresh topics to the
Topics page. It never generates or publishes videos on its own —
`AUTO_PUBLISH=false` by default, and even if set to `true`, the current
pipeline still requires an explicit click on each stage. That flag is a
placeholder for future full-automation, not wired to auto-trigger the
pipeline yet — treat every render/upload as a deliberate action.

---

## Free deployment (after the local MVP works)

The priority stated for this build: "I want to open the dashboard from my
phone." The simplest path:

1. Deploy the **frontend** (Next.js) to Vercel's free tier — connect your
   GitHub repo, set `NEXT_PUBLIC_API_URL` to your backend's public URL.
2. Keep the **backend + FFmpeg worker on this Windows PC** — free tiers of
   Render/Railway/Fly.io are not suitable for sustained FFmpeg video
   rendering (CPU/time limits, ephemeral storage). Don't assume otherwise.
3. Expose the backend securely, e.g. with a tunnel like Cloudflare Tunnel or
   ngrok, pointed at `localhost:8000`, so the hosted dashboard can reach it.
4. Once that works from your phone, you're done for now. Moving the worker
   to a paid cloud VM is a future step, not tonight's.

---

## What's deliberately NOT in this MVP

- Word-level TikTok-style caption timing (sentence/scene-level captions only)
- Kubernetes/Docker/Redis/Celery/Kafka/microservices
- PostgreSQL (SQLite is enough for one admin user)
- Complex WebSocket infra (dashboard polls / re-fetches instead)
- Automatic publishing without a human click
- Cloud rendering (this PC is the worker for now)

If any single piece breaks, the rest of the pipeline still works — see the
fallback rules baked into each service (Pexels → placeholder image, Piper →
eSpeak, etc).


Suggested lightweight workflow:

powershell
# daily work
git checkout dev
git add .
git commit -m "describe what changed"
git push

# when ready to release to prod
git checkout main
git merge dev
git push
git checkout dev