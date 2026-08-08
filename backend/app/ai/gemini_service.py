"""
Gemini AI wrapper. Every call asks for strict JSON and parses it defensively.
If GEMINI_API_KEY is still a placeholder, this raises a clear error instead of
silently failing, so the dashboard can surface a helpful message.
"""
import json
import re
import google.generativeai as genai
from app.config import settings


class GeminiError(RuntimeError):
    pass


def _client():
    if not settings.GEMINI_API_KEY or "PASTE_YOUR" in settings.GEMINI_API_KEY:
        raise GeminiError(
            "GEMINI_API_KEY is not set. Add it to backend/.env (see .env.example)."
        )
    genai.configure(api_key=settings.GEMINI_API_KEY)
    return genai.GenerativeModel(settings.GEMINI_MODEL)


def _extract_json(text: str):
    """Gemini sometimes wraps JSON in ```json fences — strip them defensively."""
    cleaned = text.strip()
    cleaned = re.sub(r"^```(json)?", "", cleaned.strip())
    cleaned = re.sub(r"```$", "", cleaned.strip())
    cleaned = cleaned.strip()
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError as e:
        # Try to find the first { ... } block as a last resort
        match = re.search(r"\{.*\}", cleaned, re.DOTALL)
        if match:
            return json.loads(match.group(0))
        raise GeminiError(f"Gemini did not return valid JSON: {e}\nRaw: {cleaned[:500]}")


def discover_trending_topics(n: int = 10) -> list[dict]:
    """
    Ask Gemini to propose currently-relevant, fast-moving technology topics
    suitable for a 60-second Shorts explainer. Gemini has no live web browsing
    here, so it reasons from its own knowledge of what's active in tech —
    treat trend_score as a heuristic, not live analytics.
    """
    model = _client()
    prompt = f"""You are a technology trend analyst for a YouTube Shorts channel
called "60-Second Tech Deep-Dives" (Fireship-style: fast, punchy, technical, no fluff).

Propose {n} technology topics that would make excellent 60-second explainer videos
right now. Mix: new frameworks/tools, AI/ML developments, programming concepts worth
revisiting, dev-tooling trends, and computer-science ideas explained in a fresh way.

Return ONLY valid JSON (no markdown fences, no commentary) in this exact shape:
{{
  "topics": [
    {{
      "title": "string, punchy, under 70 chars",
      "why_trending": "1-2 sentences on why this matters right now",
      "trend_score": number 0-100,
      "visual_potential": number 0-100,
      "shorts_potential": number 0-100
    }}
  ]
}}
"""
    resp = model.generate_content(prompt)
    data = _extract_json(resp.text)
    topics = data.get("topics", [])
    return topics[:n]


def research_and_script_topic(topic_title: str, why_trending: str = "") -> dict:
    """
    Generates: script, scene breakdown, sources, and YouTube metadata in one call.
    """
    model = _client()
    prompt = f"""You are a senior technical scriptwriter for a Fireship-style
60-second YouTube Shorts tech channel.

TOPIC: {topic_title}
CONTEXT: {why_trending}

Write a script for a 60-second vertical video following this pacing:
0-3s HOOK (grab attention, provocative or surprising)
3-10s CONTEXT (what is this, why should I care)
10-40s EXPLANATION (the core technical substance, concrete, specific)
40-52s SURPRISING/IMPORTANT INSIGHT (a non-obvious detail or implication)
52-57s CONCLUSION
57-60s CTA (short call to action, e.g. follow for more)

Rules:
- 130-160 spoken words total.
- No filler, no repeating the title verbatim, no jargon without a quick definition.
- Use concrete examples and real numbers where relevant.
- Do NOT invent statistics or facts you are not confident about. If unsure, keep it
  qualitative instead of fabricating a number.
- Fast-paced, confident, direct tone. Second person ("you") where natural.

Also produce a scene plan with 8-12 scenes covering the whole script, each scene a
few seconds long, with a short visual search query (for stock photo/video search,
2-5 words, concrete and literal) and an on-screen caption (short, punchy, <=8 words).

Also list 2-4 credible supporting sources for the technical claims (title + URL).
Only include sources you are reasonably confident actually exist (well-known docs,
official blogs, major publications). If you are not confident of a real URL, omit it
rather than inventing one.

Also produce YouTube metadata: an SEO-friendly title (<=90 chars), a description
(3-5 sentences, include relevant keywords, end with 2-3 hashtags), and 8-12 tags.

Return ONLY valid JSON (no markdown fences) in this exact shape:
{{
  "title": "string",
  "script": "string, the full narration text",
  "scenes": [
    {{"start": 0, "end": 4, "narration": "string", "visual_query": "string", "caption": "string"}}
  ],
  "sources": [
    {{"source_title": "string", "source_url": "string"}}
  ],
  "youtube_title": "string",
  "youtube_description": "string",
  "youtube_tags": ["string", "..."]
}}
"""
    resp = model.generate_content(prompt)
    data = _extract_json(resp.text)
    return data
