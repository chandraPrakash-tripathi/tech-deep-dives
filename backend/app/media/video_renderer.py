"""
FFmpeg-based renderer. Takes per-scene images + one narration audio file +
an SRT caption file, and produces a single 1080x1920 H.264 MP4.

Each scene becomes a short clip with a simple Ken Burns (slow zoom) effect,
clips are concatenated, the narration audio is attached, and captions are
burned in via the `subtitles` filter. This intentionally avoids anything
fancier than zoom/pan/fade per rule #13 ("do not build a Hollywood editor").
"""
import os
import shutil
import subprocess

WIDTH, HEIGHT = 1080, 1920
FPS = 30


class RenderError(RuntimeError):
    pass


def _check_ffmpeg():
    if shutil.which("ffmpeg") is None:
        raise RenderError(
            "ffmpeg not found on PATH. Install it and reopen your terminal "
            "(see docs/troubleshooting.md)."
        )


def render_video(
    scenes: list,
    audio_path: str,
    srt_path: str,
    out_path: str,
    total_duration: float | None = None,
) -> str:
    """
    scenes: list of dicts with keys: start_sec, end_sec, image_path
    audio_path: path to narration .wav/.mp3
    srt_path: path to .srt captions (can be None to skip burning captions)
    out_path: final .mp4 path
    """
    _check_ffmpeg()

    if not scenes:
        raise RenderError("No scenes provided to renderer.")

    work_dir = os.path.dirname(out_path)
    os.makedirs(work_dir, exist_ok=True)

    clip_paths = []
    for i, sc in enumerate(scenes):
        start = sc["start_sec"]
        end = sc["end_sec"]
        image_path = sc["image_path"]
        duration = max(0.5, end - start)

        if not image_path or not os.path.exists(image_path):
            raise RenderError(f"Scene {i} is missing an image at '{image_path}'.")

        clip_path = os.path.join(work_dir, f"_clip_{i:02d}.mp4")

        # Ken Burns: slow zoom in over the duration of the clip.
        total_frames = int(duration * FPS)
        zoompan = (
            f"zoompan=z='min(zoom+0.0007,1.15)':d={total_frames}:"
            f"x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s={WIDTH}x{HEIGHT}:fps={FPS}"
        )
        vf = (
            f"scale={WIDTH}:{HEIGHT}:force_original_aspect_ratio=increase,"
            f"crop={WIDTH}:{HEIGHT},{zoompan},"
            f"fade=t=in:st=0:d=0.25,fade=t=out:st={max(0, duration - 0.25)}:d=0.25"
        )

        cmd = [
            "ffmpeg", "-y",
            "-loop", "1", "-i", image_path,
            "-t", str(duration),
            "-vf", vf,
            "-c:v", "libx264", "-pix_fmt", "yuv420p",
            "-r", str(FPS),
            clip_path,
        ]
        proc = subprocess.run(cmd, capture_output=True, text=True)
        if proc.returncode != 0:
            raise RenderError(f"FFmpeg failed on scene {i}: {proc.stderr[-1500:]}")
        clip_paths.append(clip_path)

    # Concat all scene clips
    concat_list_path = os.path.join(work_dir, "_concat_list.txt")
    with open(concat_list_path, "w") as f:
        for c in clip_paths:
            f.write(f"file '{os.path.abspath(c)}'\n")

    concatenated_path = os.path.join(work_dir, "_concatenated.mp4")
    cmd = [
        "ffmpeg", "-y",
        "-f", "concat", "-safe", "0", "-i", concat_list_path,
        "-c", "copy",
        concatenated_path,
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RenderError(f"FFmpeg concat failed: {proc.stderr[-1500:]}")

    # Attach audio (+ optionally burn captions) in the final pass
    vf_final = None
    if srt_path and os.path.exists(srt_path):
        # subtitles filter needs escaped path on some platforms; keep it simple/relative
        escaped = srt_path.replace("\\", "/").replace(":", "\\:")
        vf_final = (
            f"subtitles='{escaped}':force_style="
            "'FontName=Arial,FontSize=16,PrimaryColour=&H00FFFFFF,"
            "OutlineColour=&H00000000,BorderStyle=3,Outline=2,"
            "Alignment=2,MarginV=180'"
        )

    cmd = ["ffmpeg", "-y", "-i", concatenated_path]
    has_audio = audio_path and os.path.exists(audio_path)
    if has_audio:
        cmd += ["-i", audio_path]

    if vf_final:
        cmd += ["-vf", vf_final]

    cmd += ["-c:v", "libx264", "-pix_fmt", "yuv420p"]
    if has_audio:
        cmd += ["-c:a", "aac", "-shortest"]
    if total_duration:
        cmd += ["-t", str(total_duration)]
    cmd += [out_path]

    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RenderError(f"FFmpeg final render failed: {proc.stderr[-1500:]}")

    # Cleanup intermediate files
    for c in clip_paths:
        try:
            os.remove(c)
        except OSError:
            pass
    for p in (concat_list_path, concatenated_path):
        try:
            os.remove(p)
        except OSError:
            pass

    return out_path
