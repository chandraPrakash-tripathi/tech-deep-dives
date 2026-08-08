from typing import List, Optional
from datetime import datetime
from pydantic import BaseModel


# ---------- Auth ----------
class LoginRequest(BaseModel):
    username: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


# ---------- Topics ----------
class TopicOut(BaseModel):
    id: str
    title: str
    why_trending: str
    trend_score: float
    visual_potential: float
    shorts_potential: float
    source: str
    status: str

    class Config:
        from_attributes = True


# ---------- Scenes ----------
class SceneOut(BaseModel):
    id: str
    order_index: int
    start_sec: float
    end_sec: float
    narration: str
    visual_query: str
    caption: str
    image_path: str

    class Config:
        from_attributes = True


# ---------- Source ----------
class SourceItem(BaseModel):
    source_title: str
    source_url: str


# ---------- Videos ----------
class VideoOut(BaseModel):
    id: str
    topic_id: Optional[str]
    title: str
    script: str
    description: str
    tags: str
    status: str
    stage_status_json: str
    failure_reason: str
    video_path: str
    youtube_url: str
    created_at: datetime

    class Config:
        from_attributes = True


class VideoDetailOut(VideoOut):
    scenes: List[SceneOut] = []
    sources_json: str = "[]"


# ---------- Stats ----------
class StatsOut(BaseModel):
    total_topics: int
    pending_videos: int
    generated_videos: int
    published_videos: int
    failed_jobs: int
