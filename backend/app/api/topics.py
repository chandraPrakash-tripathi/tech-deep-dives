from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app import models
from app.schemas import TopicOut
from app.auth.dependencies import get_current_user
from app.ai import gemini_service

router = APIRouter(prefix="/api/topics", tags=["topics"])


@router.post("/discover", response_model=List[TopicOut])
def discover_topics(
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    try:
        topics_data = gemini_service.discover_trending_topics(n=10)
    except gemini_service.GeminiError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Gemini request failed: {e}")

    created = []
    for t in topics_data:
        topic = models.Topic(
            title=t.get("title", "Untitled"),
            why_trending=t.get("why_trending", ""),
            trend_score=float(t.get("trend_score", 0)),
            visual_potential=float(t.get("visual_potential", 0)),
            shorts_potential=float(t.get("shorts_potential", 0)),
            source="gemini",
            status="NEW",
        )
        db.add(topic)
        created.append(topic)
    db.commit()
    for t in created:
        db.refresh(t)
    return created


@router.get("", response_model=List[TopicOut])
def list_topics(db: Session = Depends(get_db), user: models.User = Depends(get_current_user)):
    return db.query(models.Topic).order_by(models.Topic.created_at.desc()).limit(100).all()


@router.post("/{topic_id}/queue", response_model=TopicOut)
def queue_topic(topic_id: str, db: Session = Depends(get_db), user: models.User = Depends(get_current_user)):
    topic = db.query(models.Topic).filter(models.Topic.id == topic_id).first()
    if not topic:
        raise HTTPException(status_code=404, detail="Topic not found")
    topic.status = "QUEUED"
    db.commit()
    db.refresh(topic)
    return topic


@router.post("/{topic_id}/ignore", response_model=TopicOut)
def ignore_topic(topic_id: str, db: Session = Depends(get_db), user: models.User = Depends(get_current_user)):
    topic = db.query(models.Topic).filter(models.Topic.id == topic_id).first()
    if not topic:
        raise HTTPException(status_code=404, detail="Topic not found")
    topic.status = "IGNORED"
    db.commit()
    db.refresh(topic)
    return topic


@router.delete("/{topic_id}")
def delete_topic(topic_id: str, db: Session = Depends(get_db), user: models.User = Depends(get_current_user)):
    topic = db.query(models.Topic).filter(models.Topic.id == topic_id).first()
    if not topic:
        raise HTTPException(status_code=404, detail="Topic not found")
    db.delete(topic)
    db.commit()
    return {"ok": True}
