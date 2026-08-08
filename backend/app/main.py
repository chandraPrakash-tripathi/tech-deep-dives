import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import init_db
from app.api import auth_routes, topics, videos, stats, youtube_routes
from app.scheduler import start_scheduler
from app.config import settings

logging.basicConfig(level=logging.INFO)

app = FastAPI(title="60-Second Tech Deep-Dives API", version="0.1.0")

# Dashboard runs on localhost:3000 in dev
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_routes.router)
app.include_router(topics.router)
app.include_router(videos.router)
app.include_router(stats.router)
app.include_router(youtube_routes.router)


@app.on_event("startup")
def on_startup():
    init_db()
    try:
        start_scheduler()
    except Exception as e:
        logging.warning("Scheduler failed to start (non-fatal): %s", e)


@app.get("/")
def root():
    return {"status": "ok", "service": "tech-deep-dives-api"}


@app.get("/health")
def health():
    return {"status": "healthy"}
