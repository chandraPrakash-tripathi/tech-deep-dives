"""
Pexels image search + download, with a local-placeholder fallback so the
pipeline never hard-blocks if Pexels is down or the API key is missing.
"""
import os
import requests
from PIL import Image, ImageDraw, ImageFont
from app.config import settings

PEXELS_SEARCH_URL = "https://api.pexels.com/v1/search"


def _placeholder_image(path: str, text: str):
    """Generate a simple 1080x1920 placeholder image with the query text on it."""
    img = Image.new("RGB", (1080, 1920), color=(20, 20, 30))
    draw = ImageDraw.Draw(img)
    try:
        font = ImageFont.load_default()
    except Exception:
        font = None
    wrapped = text if len(text) < 40 else text[:40] + "..."
    draw.text((60, 900), wrapped, fill=(230, 230, 230), font=font)
    img.save(path, "JPEG")


def search_and_download(query: str, out_path: str) -> str:
    """
    Downloads the best-matching portrait image for `query` to `out_path`.
    Falls back to a generated placeholder if Pexels is unavailable/unconfigured.
    Returns out_path.
    """
    api_key = settings.PEXELS_API_KEY
    if not api_key or "PASTE_YOUR" in api_key:
        _placeholder_image(out_path, query)
        return out_path

    try:
        headers = {"Authorization": api_key}
        params = {"query": query, "per_page": 5, "orientation": "portrait"}
        r = requests.get(PEXELS_SEARCH_URL, headers=headers, params=params, timeout=15)
        r.raise_for_status()
        data = r.json()
        photos = data.get("photos", [])
        if not photos:
            _placeholder_image(out_path, query)
            return out_path

        best = photos[0]
        img_url = best["src"].get("portrait") or best["src"].get("large") or best["src"]["original"]
        img_resp = requests.get(img_url, timeout=20)
        img_resp.raise_for_status()
        with open(out_path, "wb") as f:
            f.write(img_resp.content)
        return out_path
    except Exception:
        # Any failure (network, quota, bad response) -> never block the pipeline
        _placeholder_image(out_path, query)
        return out_path
