"""
APScheduler job: every DISCOVERY_INTERVAL_HOURS, discover trending topics and
store the top 10 for review in the dashboard. This is opt-in convenience —
the manual "Discover Trending Topics" button always works regardless.

Never auto-publishes. Publishing to YouTube always requires an explicit
/videos/{id}/upload call, and even then only proceeds if the human clicks it
in the dashboard. AUTO_PUBLISH in .env is reserved for future automation and
defaults to false.
"""
import logging
from apscheduler.schedulers.background import BackgroundScheduler

from app.config import settings
from app.database import SessionLocal
from app import models
from app.ai import gemini_service

logger = logging.getLogger("scheduler")

scheduler = BackgroundScheduler()


def discover_job():
    db = SessionLocal()
    try:
        topics_data = gemini_service.discover_trending_topics(n=10)
        for t in topics_data:
            topic = models.Topic(
                title=t.get("title", "Untitled"),
                why_trending=t.get("why_trending", ""),
                trend_score=float(t.get("trend_score", 0)),
                visual_potential=float(t.get("visual_potential", 0)),
                shorts_potential=float(t.get("shorts_potential", 0)),
                source="gemini-scheduled",
                status="NEW",
            )
            db.add(topic)
        db.commit()
        logger.info("Scheduled topic discovery completed: %d topics", len(topics_data))
    except Exception as e:
        logger.warning("Scheduled topic discovery failed (will retry next interval): %s", e)
    finally:
        db.close()


def start_scheduler():
    if scheduler.running:
        return
    scheduler.add_job(
        discover_job,
        "interval",
        hours=settings.DISCOVERY_INTERVAL_HOURS,
        id="discover_topics",
        replace_existing=True,
    )
    scheduler.start()
