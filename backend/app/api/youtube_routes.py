from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import RedirectResponse

from app import models
from app.auth.dependencies import get_current_user
from app.youtube import youtube_service

router = APIRouter(prefix="/api/youtube", tags=["youtube"])


@router.get("/status")
def status(user: models.User = Depends(get_current_user)):
    return {"authenticated": youtube_service.is_authenticated()}


@router.get("/authorize")
def authorize(user: models.User = Depends(get_current_user)):
    try:
        url = youtube_service.get_authorization_url()
    except youtube_service.YouTubeAuthError as e:
        raise HTTPException(status_code=400, detail=str(e))
    return {"authorization_url": url}


@router.get("/oauth2callback")
def oauth2callback(code: str):
    """
    Google redirects here after consent. No auth dependency here since Google
    calls this directly (not the frontend with a bearer token).
    """
    try:
        youtube_service.exchange_code_for_token(code)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"OAuth exchange failed: {e}")
    return RedirectResponse(url="http://localhost:3000/videos?youtube_connected=1")
