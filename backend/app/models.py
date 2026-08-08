import uuid
import datetime as dt
from sqlalchemy import (
    Column, String, Integer, Float, Boolean, DateTime, ForeignKey, Text
)
from sqlalchemy.orm import relationship
from app.database import Base


def gen_id():
    return str(uuid.uuid4())


class User(Base):
    __tablename__ = "users"
    id = Column(String, primary_key=True, default=gen_id)
    username = Column(String, unique=True, nullable=False, index=True)
    hashed_password = Column(String, nullable=False)
    created_at = Column(DateTime, default=dt.datetime.utcnow)


class Topic(Base):
    __tablename__ = "topics"
    id = Column(String, primary_key=True, default=gen_id)
    title = Column(String, nullable=False)
    why_trending = Column(Text, default="")
    trend_score = Column(Float, default=0.0)
    visual_potential = Column(Float, default=0.0)
    shorts_potential = Column(Float, default=0.0)
    source = Column(String, default="gemini")
    status = Column(String, default="NEW")  # NEW, QUEUED, IGNORED, GENERATED
    created_at = Column(DateTime, default=dt.datetime.utcnow)

    videos = relationship("Video", back_populates="topic")


class Video(Base):
    __tablename__ = "videos"
    id = Column(String, primary_key=True, default=gen_id)
    topic_id = Column(String, ForeignKey("topics.id"), nullable=True)
    title = Column(String, default="")
    script = Column(Text, default="")
    description = Column(Text, default="")
    tags = Column(Text, default="")  # comma separated
    sources_json = Column(Text, default="[]")  # [{source_title, source_url}]
    status = Column(String, default="DRAFT")
    # DRAFT, SCRIPTING, GENERATING, RENDERING, READY, UPLOADING, PUBLISHED, FAILED
    stage_status_json = Column(Text, default="{}")
    failure_reason = Column(Text, default="")
    audio_path = Column(String, default="")
    video_path = Column(String, default="")
    thumbnail_path = Column(String, default="")
    youtube_url = Column(String, default="")
    youtube_video_id = Column(String, default="")
    created_at = Column(DateTime, default=dt.datetime.utcnow)
    updated_at = Column(DateTime, default=dt.datetime.utcnow, onupdate=dt.datetime.utcnow)

    topic = relationship("Topic", back_populates="videos")
    scenes = relationship("VideoScene", back_populates="video", cascade="all, delete-orphan")
    assets = relationship("Asset", back_populates="video", cascade="all, delete-orphan")


class VideoScene(Base):
    __tablename__ = "video_scenes"
    id = Column(String, primary_key=True, default=gen_id)
    video_id = Column(String, ForeignKey("videos.id"), nullable=False)
    order_index = Column(Integer, default=0)
    start_sec = Column(Float, default=0.0)
    end_sec = Column(Float, default=0.0)
    narration = Column(Text, default="")
    visual_query = Column(String, default="")
    caption = Column(Text, default="")
    image_path = Column(String, default="")

    video = relationship("Video", back_populates="scenes")


class Asset(Base):
    __tablename__ = "assets"
    id = Column(String, primary_key=True, default=gen_id)
    video_id = Column(String, ForeignKey("videos.id"), nullable=False)
    kind = Column(String, default="image")  # image, audio, video, thumbnail
    path = Column(String, default="")
    created_at = Column(DateTime, default=dt.datetime.utcnow)

    video = relationship("Video", back_populates="assets")


class Job(Base):
    __tablename__ = "jobs"
    id = Column(String, primary_key=True, default=gen_id)
    video_id = Column(String, ForeignKey("videos.id"), nullable=True)
    job_type = Column(String, default="")  # discover, script, media, render, upload
    status = Column(String, default="PENDING")  # PENDING, RUNNING, DONE, FAILED
    message = Column(Text, default="")
    created_at = Column(DateTime, default=dt.datetime.utcnow)
    updated_at = Column(DateTime, default=dt.datetime.utcnow, onupdate=dt.datetime.utcnow)
