"""
Central configuration. Reads from .env (see .env.example at project root).
"""
import os
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # --- AI ---
    GEMINI_API_KEY: str = "PASTE_YOUR_GEMINI_API_KEY_HERE"
    GEMINI_MODEL: str = "gemini-1.5-pro"

    # --- Images ---
    PEXELS_API_KEY: str = "PASTE_YOUR_PEXELS_API_KEY_HERE"

    # --- YouTube OAuth ---
    YOUTUBE_CLIENT_ID: str = "PASTE_YOUR_YOUTUBE_CLIENT_ID_HERE"
    YOUTUBE_CLIENT_SECRET: str = "PASTE_YOUR_YOUTUBE_CLIENT_SECRET_HERE"
    YOUTUBE_REDIRECT_URI: str = "http://localhost:8000/api/youtube/oauth2callback"

    # --- Auth ---
    JWT_SECRET: str = "PASTE_A_RANDOM_LONG_SECRET_STRING_HERE"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_MINUTES: int = 60 * 24  # 1 day

    # --- DB ---
    DATABASE_URL: str = "sqlite:///./data.db"

    # --- Admin bootstrap (used only by scripts/create_admin.py) ---
    ADMIN_USERNAME: str = "admin"
    ADMIN_PASSWORD: str = "PASTE_A_STRONG_ADMIN_PASSWORD_HERE"

    # --- Automation ---
    AUTO_PUBLISH: bool = False
    DISCOVERY_INTERVAL_HOURS: int = 4

    # --- Paths ---
    DATA_DIR: str = os.path.join(os.path.dirname(__file__), "..", "..", "data")

    # NOTE: this is resolved relative to the current working directory, which
    # should be backend/ when you run uvicorn (see README). So this expects
    # a file at backend/.env — copy .env.example there and fill it in.
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


settings = Settings()

# Make sure data folders exist at import time
os.makedirs(os.path.join(settings.DATA_DIR, "assets"), exist_ok=True)
os.makedirs(os.path.join(settings.DATA_DIR, "audio"), exist_ok=True)
os.makedirs(os.path.join(settings.DATA_DIR, "videos"), exist_ok=True)
