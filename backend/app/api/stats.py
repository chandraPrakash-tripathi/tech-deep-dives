from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app import models
from app.schemas import StatsOut
from app.auth.dependencies import get_current_user

router = APIRouter(prefix="/api/stats", tags=["stats"])


@router.get("", response_model=StatsOut)
def get_stats(db: Session = Depends(get_db), user: models.User = Depends(get_current_user)):
    total_topics = db.query(models.Topic).count()
    pending_videos = db.query(models.Video).filter(
        models.Video.status.in_(["DRAFT", "SCRIPTING", "GENERATING", "RENDERING", "UPLOADING"])
    ).count()
    generated_videos = db.query(models.Video).filter(models.Video.status == "READY").count()
    published_videos = db.query(models.Video).filter(models.Video.status == "PUBLISHED").count()
    failed_jobs = db.query(models.Video).filter(models.Video.status == "FAILED").count()

    return StatsOut(
        total_topics=total_topics,
        pending_videos=pending_videos,
        generated_videos=generated_videos,
        published_videos=published_videos,
        failed_jobs=failed_jobs,
    )
