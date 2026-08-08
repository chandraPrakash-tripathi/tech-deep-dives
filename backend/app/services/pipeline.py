"""
Orchestrates the end-to-end pipeline stage by stage. Each function updates
the Video row's stage_status_json so the dashboard can show per-stage
progress (rule #29 — never fail silently).
"""
import os
import json
import datetime as dt
from sqlalchemy.orm import Session

from app import models
from app.config import settings
from app.ai import gemini_service
from app.media import pexels_service, tts_service, caption_service, video_renderer
from app.youtube import youtube_service


STAGES = ["script", "media", "render", "upload"]


def _set_stage(video: models.Video, stage: str, status: str, detail: str = ""):
    stages = json.loads(video.stage_status_json or "{}")
    stages[stage] = {"status": status, "detail": detail, "updated_at": dt.datetime.utcnow().isoformat()}
    video.stage_status_json = json.dumps(stages)


def _video_dir(video_id: str) -> str:
    d = os.path.join(settings.DATA_DIR, "videos", video_id)
    os.makedirs(d, exist_ok=True)
    return d


def generate_script(db: Session, video: models.Video, topic_title: str, why_trending: str = ""):
    """Stage 1: Gemini research + script + scene plan + sources + metadata."""
    video.status = "SCRIPTING"
    _set_stage(video, "script", "RUNNING")
    db.commit()
    try:
        data = gemini_service.research_and_script_topic(topic_title, why_trending)

        video.title = data.get("youtube_title") or data.get("title") or topic_title
        video.script = data.get("script", "")
        video.description = data.get("youtube_description", "")
        video.tags = ",".join(data.get("youtube_tags", []))
        video.sources_json = json.dumps(data.get("sources", []))

        # Replace scenes
        video.scenes.clear()
        for i, sc in enumerate(data.get("scenes", [])):
            scene = models.VideoScene(
                video_id=video.id,
                order_index=i,
                start_sec=float(sc.get("start", i * 5)),
                end_sec=float(sc.get("end", (i + 1) * 5)),
                narration=sc.get("narration", ""),
                visual_query=sc.get("visual_query", topic_title),
                caption=sc.get("caption", ""),
            )
            db.add(scene)

        _set_stage(video, "script", "DONE")
        video.status = "DRAFT"  # ready for media generation
        db.commit()
        return video
    except Exception as e:
        _set_stage(video, "script", "FAILED", str(e))
        video.status = "FAILED"
        video.failure_reason = f"Script generation failed: {e}"
        db.commit()
        raise


def generate_media(db: Session, video: models.Video):
    """Stage 2: download scene images (Pexels) + synthesize narration audio (TTS)."""
    video.status = "GENERATING"
    _set_stage(video, "media", "RUNNING")
    db.commit()
    try:
        vdir = _video_dir(video.id)

        # Images per scene
        scenes = sorted(video.scenes, key=lambda s: s.order_index)
        for sc in scenes:
            img_path = os.path.join(vdir, f"scene_{sc.order_index:02d}.jpg")
            pexels_service.search_and_download(sc.visual_query or video.title, img_path)
            sc.image_path = img_path
            db.add(models.Asset(video_id=video.id, kind="image", path=img_path))

        # Narration audio (single file for the whole script)
        audio_path = os.path.join(vdir, "narration.wav")
        result = tts_service.synthesize(video.script, audio_path)
        if not result["ok"]:
            raise RuntimeError(result.get("error", "TTS failed"))
        video.audio_path = audio_path
        db.add(models.Asset(video_id=video.id, kind="audio", path=audio_path))

        _set_stage(video, "media", "DONE", f"TTS engine: {result['engine']}")
        db.commit()
        return video
    except Exception as e:
        _set_stage(video, "media", "FAILED", str(e))
        video.status = "FAILED"
        video.failure_reason = f"Media generation failed: {e}"
        db.commit()
        raise


def render_video(db: Session, video: models.Video):
    """Stage 3: captions (SRT) + FFmpeg render to final MP4."""
    video.status = "RENDERING"
    _set_stage(video, "render", "RUNNING")
    db.commit()
    try:
        vdir = _video_dir(video.id)
        scenes = sorted(video.scenes, key=lambda s: s.order_index)

        srt_path = os.path.join(vdir, "captions.srt")
        caption_service.build_srt(scenes, srt_path)

        out_path = os.path.join(vdir, "final.mp4")
        scene_dicts = [
            {"start_sec": s.start_sec, "end_sec": s.end_sec, "image_path": s.image_path}
            for s in scenes
        ]
        total_duration = scenes[-1].end_sec if scenes else None

        video_renderer.render_video(
            scenes=scene_dicts,
            audio_path=video.audio_path,
            srt_path=srt_path,
            out_path=out_path,
            total_duration=total_duration,
        )
        video.video_path = out_path
        db.add(models.Asset(video_id=video.id, kind="video", path=out_path))

        _set_stage(video, "render", "DONE")
        video.status = "READY"
        db.commit()
        return video
    except Exception as e:
        _set_stage(video, "render", "FAILED", str(e))
        video.status = "FAILED"
        video.failure_reason = f"Render failed: {e}"
        db.commit()
        raise


def upload_to_youtube(db: Session, video: models.Video, privacy_status: str = "unlisted"):
    """Stage 4: upload the rendered MP4 to YouTube."""
    video.status = "UPLOADING"
    _set_stage(video, "upload", "RUNNING")
    db.commit()
    try:
        if not video.video_path or not os.path.exists(video.video_path):
            raise RuntimeError("No rendered video file found. Render the video first.")

        result = youtube_service.upload_video(
            video_path=video.video_path,
            title=video.title,
            description=video.description,
            tags=[t for t in video.tags.split(",") if t],
            privacy_status=privacy_status,
        )
        video.youtube_video_id = result["video_id"]
        video.youtube_url = result["url"]
        _set_stage(video, "upload", "DONE")
        video.status = "PUBLISHED"
        db.commit()
        return video
    except Exception as e:
        _set_stage(video, "upload", "FAILED", str(e))
        video.status = "FAILED"
        video.failure_reason = f"YouTube upload failed: {e}"
        db.commit()
        raise
