"""
YouTube Data API v3: OAuth2 flow + resumable video upload.

Token storage: tonight's MVP stores the OAuth token in a single local file
(data/youtube_token.json). That's fine for a single-admin local tool; if you
later add multiple users, move this into the DB per-user.
"""
import os
import json
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import Flow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

from app.config import settings

SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]
TOKEN_PATH = os.path.join(settings.DATA_DIR, "youtube_token.json")


class YouTubeAuthError(RuntimeError):
    pass


def _client_config():
    if "PASTE_YOUR" in settings.YOUTUBE_CLIENT_ID or "PASTE_YOUR" in settings.YOUTUBE_CLIENT_SECRET:
        raise YouTubeAuthError(
            "YOUTUBE_CLIENT_ID / YOUTUBE_CLIENT_SECRET are not set. "
            "See docs/youtube.md for how to create OAuth credentials."
        )
    return {
        "web": {
            "client_id": settings.YOUTUBE_CLIENT_ID,
            "client_secret": settings.YOUTUBE_CLIENT_SECRET,
            "auth_uri": "https://accounts.google.com/o/oauth2/auth",
            "token_uri": "https://oauth2.googleapis.com/token",
            "redirect_uris": [settings.YOUTUBE_REDIRECT_URI],
        }
    }


def get_authorization_url() -> str:
    flow = Flow.from_client_config(_client_config(), scopes=SCOPES, redirect_uri=settings.YOUTUBE_REDIRECT_URI)
    auth_url, _ = flow.authorization_url(access_type="offline", prompt="consent")
    return auth_url


def exchange_code_for_token(code: str) -> None:
    flow = Flow.from_client_config(_client_config(), scopes=SCOPES, redirect_uri=settings.YOUTUBE_REDIRECT_URI)
    flow.fetch_token(code=code)
    creds = flow.credentials
    _save_credentials(creds)


def _save_credentials(creds: Credentials):
    with open(TOKEN_PATH, "w") as f:
        f.write(creds.to_json())


def _load_credentials() -> Credentials | None:
    if not os.path.exists(TOKEN_PATH):
        return None
    with open(TOKEN_PATH, "r") as f:
        data = json.load(f)
    creds = Credentials.from_authorized_user_info(data, SCOPES)
    if creds and creds.expired and creds.refresh_token:
        creds.refresh(Request())
        _save_credentials(creds)
    return creds


def is_authenticated() -> bool:
    creds = _load_credentials()
    return bool(creds and creds.valid)


def upload_video(
    video_path: str,
    title: str,
    description: str,
    tags: list[str],
    privacy_status: str = "unlisted",
) -> dict:
    creds = _load_credentials()
    if not creds or not creds.valid:
        raise YouTubeAuthError(
            "Not authenticated with YouTube yet. Visit /api/youtube/authorize first."
        )

    youtube = build("youtube", "v3", credentials=creds)

    body = {
        "snippet": {
            "title": title[:100],
            "description": description[:5000],
            "tags": tags[:15],
            "categoryId": "28",  # Science & Technology
        },
        "status": {
            "privacyStatus": privacy_status,  # 'unlisted' during dev, 'public' after testing
            "selfDeclaredMadeForKids": False,
        },
    }

    media = MediaFileUpload(video_path, chunksize=-1, resumable=True, mimetype="video/mp4")
    request = youtube.videos().insert(part="snippet,status", body=body, media_body=media)

    response = None
    while response is None:
        status, response = request.next_chunk()

    video_id = response["id"]
    return {
        "video_id": video_id,
        "url": f"https://www.youtube.com/watch?v={video_id}",
    }
