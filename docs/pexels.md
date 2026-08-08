# Pexels Setup

## 1. Get an API key

1. Go to https://www.pexels.com/api/
2. Click **Get Started**, sign up / log in
3. Once approved (usually instant), find your API key on
   https://www.pexels.com/api/new/ or your account dashboard

## 2. Add it to `.env`

Edit `backend/.env`:

```env
PEXELS_API_KEY=your-actual-key-here
```

Restart the backend after editing `.env`.

## 3. Test it

```powershell
# from backend/, venv activated
python -c "from app.media.pexels_service import search_and_download; print(search_and_download('server room', 'test.jpg'))"
```

This should download `test.jpg` into your current directory. Open it to
confirm it's a real photo, not the generated placeholder (a plain dark image
with the query text on it).

## Behavior notes

- If `PEXELS_API_KEY` is missing/placeholder, or if Pexels returns an error
  or no results, the pipeline automatically falls back to a generated
  placeholder image instead of failing the whole render (see rule: never
  block the pipeline on a single stage).
- This means a video can render successfully even without a working Pexels
  key — it'll just look plain. Add a real key for actual stock photography.

## Common errors

### `401 Unauthorized`
Key is missing, wrong, or still the placeholder value.

### `429 Too Many Requests`
Free tier is rate-limited (200 requests/hour, 20,000/month by default). The
pipeline will silently fall back to placeholders if this happens mid-run —
check the video's "media" stage detail in the dashboard if images look wrong.
