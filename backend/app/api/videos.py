from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from typing import List
import os

from app.database import get_db
from app import models
from app.schemas import VideoOut, VideoDetailOut
from app.auth.dependencies import get_current_user
from app.auth.auth import decode_access_token
from app.services import pipeline
from app.ai.gemini_service import GeminiError
from app.youtube.youtube_service import YouTubeAuthError

router = APIRouter(prefix="/api/videos", tags=["videos"])


def _video_or_404(db: Session, video_id: str) -> models.Video:
    video = db.query(models.Video).filter(models.Video.id == video_id).first()
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")
    return video


@router.post("/from-topic/{topic_id}", response_model=VideoOut)
def create_video_from_topic(
    topic_id: str, db: Session = Depends(get_db), user: models.User = Depends(get_current_user)
):
    topic = db.query(models.Topic).filter(models.Topic.id == topic_id).first()
    if not topic:
        raise HTTPException(status_code=404, detail="Topic not found")

    video = models.Video(topic_id=topic.id, title=topic.title, status="DRAFT")
    db.add(video)
    topic.status = "GENERATED"
    db.commit()
    db.refresh(video)
    return video


@router.get("", response_model=List[VideoOut])
def list_videos(db: Session = Depends(get_db), user: models.User = Depends(get_current_user)):
    return db.query(models.Video).order_by(models.Video.created_at.desc()).limit(200).all()


@router.get("/{video_id}", response_model=VideoDetailOut)
def get_video(video_id: str, db: Session = Depends(get_db), user: models.User = Depends(get_current_user)):
    return _video_or_404(db, video_id)


@router.get("/{video_id}/preview")
def preview_video(video_id: str, token: str | None = None, db: Session = Depends(get_db)):
    # <video> tags can't send an Authorization header, so this endpoint also
    # accepts ?token=... as a query param (same JWT used everywhere else).
    if not token:
        raise HTTPException(status_code=401, detail="Missing token")
    try:
        username = decode_access_token(token)
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid token")
    if not db.query(models.User).filter(models.User.username == username).first():
        raise HTTPException(status_code=401, detail="Invalid token")

    video = _video_or_404(db, video_id)
    if not video.video_path or not os.path.exists(video.video_path):
        raise HTTPException(status_code=404, detail="Rendered video not found yet")
    return FileResponse(video.video_path, media_type="video/mp4", filename=f"{video.title or 'video'}.mp4")


@router.post("/{video_id}/generate", response_model=VideoOut)
def generate_script(video_id: str, db: Session = Depends(get_db), user: models.User = Depends(get_current_user)):
    video = _video_or_404(db, video_id)
    topic_title = video.topic.title if video.topic else video.title
    why_trending = video.topic.why_trending if video.topic else ""
    try:
        return pipeline.generate_script(db, video, topic_title, why_trending)
    except GeminiError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/{video_id}/media", response_model=VideoOut)
def generate_media(video_id: str, db: Session = Depends(get_db), user: models.User = Depends(get_current_user)):
    video = _video_or_404(db, video_id)
    try:
        return pipeline.generate_media(db, video)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/{video_id}/render", response_model=VideoOut)
def render(video_id: str, db: Session = Depends(get_db), user: models.User = Depends(get_current_user)):
    video = _video_or_404(db, video_id)
    try:
        return pipeline.render_video(db, video)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/{video_id}/upload", response_model=VideoOut)
def upload(video_id: str, db: Session = Depends(get_db), user: models.User = Depends(get_current_user)):
    video = _video_or_404(db, video_id)
    try:
        return pipeline.upload_to_youtube(db, video, privacy_status="unlisted")
    except YouTubeAuthError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/{video_id}")
def delete_video(video_id: str, db: Session = Depends(get_db), user: models.User = Depends(get_current_user)):
    video = _video_or_404(db, video_id)
    db.delete(video)
    db.commit()
    return {"ok": True}
