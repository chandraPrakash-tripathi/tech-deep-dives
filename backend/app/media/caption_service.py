"""
Caption generation for the MVP: sentence/scene-level captions (not word-level
TikTok-style timing — that's explicitly out of scope for tonight, see rule #12).

Builds an .srt from the scene list. FFmpeg burns this into the video via the
subtitles filter for reliable, readable, vertical-friendly captions.
"""


def _srt_timestamp(seconds: float) -> str:
    if seconds < 0:
        seconds = 0
    ms = int(round((seconds - int(seconds)) * 1000))
    s = int(seconds) % 60
    m = (int(seconds) // 60) % 60
    h = int(seconds) // 3600
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def build_srt(scenes: list, out_srt_path: str) -> str:
    """
    scenes: list of dicts/objects with start_sec, end_sec, caption (attribute or key access)
    """
    lines = []
    for i, sc in enumerate(scenes, start=1):
        start = sc["start_sec"] if isinstance(sc, dict) else sc.start_sec
        end = sc["end_sec"] if isinstance(sc, dict) else sc.end_sec
        caption = sc["caption"] if isinstance(sc, dict) else sc.caption
        caption = (caption or "").strip()
        if not caption:
            continue
        lines.append(str(i))
        lines.append(f"{_srt_timestamp(start)} --> {_srt_timestamp(end)}")
        lines.append(caption)
        lines.append("")

    with open(out_srt_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    return out_srt_path
