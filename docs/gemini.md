# Gemini Setup

## 1. Get an API key

1. Go to https://aistudio.google.com/app/apikey
2. Sign in with a Google account
3. Click **Create API key** (choose "Create API key in new project" if you
   don't have one)
4. Copy the key

## 2. Add it to `.env`

Edit `backend/.env`:

```env
GEMINI_API_KEY=your-actual-key-here
GEMINI_MODEL=gemini-1.5-pro
```

Restart the backend after editing `.env`.

If you're rate-limited or want a faster/cheaper model, you can switch
`GEMINI_MODEL` to `gemini-1.5-flash` — it works fine for this pipeline and
has a more generous free-tier quota.

## 3. Test it

With the backend running:

```powershell
# from backend/, venv activated
python -c "from app.ai.gemini_service import discover_trending_topics; print(discover_trending_topics(3))"
```

You should see a Python list of 3 topic dicts printed. If you get an error,
see the errors below.

Or just click **Discover Trending Topics** in the dashboard once logged in —
errors surface there too.

## Common errors

### `GEMINI_API_KEY is not set`
`backend/.env` still has the placeholder value. Double check you saved the
file and restarted `uvicorn`.

### `400 API key not valid`
The key was copied incorrectly (extra space, truncated) or has been revoked.
Generate a new one at the link above.

### `429 Resource has been exhausted` / quota errors
You've hit the free-tier rate limit (requests per minute or per day). Wait a
minute and retry, or switch `GEMINI_MODEL` to `gemini-1.5-flash` which has a
higher free quota.

### Gemini did not return valid JSON
Rare, but can happen if the model adds commentary despite instructions. The
service already strips ```json fences and tries to extract the first
`{...}` block automatically. If it still fails, just retry — LLM output
isn't 100% deterministic, and Gemini usually succeeds on a second try.
