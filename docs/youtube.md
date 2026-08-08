# YouTube Setup

You need OAuth credentials so the app can upload videos to *your* YouTube
channel. This takes about 10 minutes the first time.

## 1. Create a Google Cloud project

1. Go to https://console.cloud.google.com/
2. Top-left project dropdown → **New Project**
3. Name it e.g. `tech-deep-dives`, click **Create**, wait for it to switch to that project.

## 2. Enable the YouTube Data API v3

1. Left menu → **APIs & Services** → **Library**
2. Search "YouTube Data API v3"
3. Click it → **Enable**

## 3. Configure the OAuth consent screen

1. **APIs & Services** → **OAuth consent screen**
2. User type: **External** → Create
3. Fill in app name (`Tech Deep-Dives`), your email for support + developer contact
4. Scopes step: click **Add or Remove Scopes**, search `youtube.upload`, check it, save
5. Test users step: **add your own Google account email** (required while the app is in "Testing" mode)
6. Save through to the summary page

> While the app is unverified, only the test users you add can authorize it.
> That's fine — this is a personal tool.

## 4. Create OAuth credentials

1. **APIs & Services** → **Credentials** → **Create Credentials** → **OAuth client ID**
2. Application type: **Web application**
3. Name: `tech-deep-dives-backend`
4. Under **Authorized redirect URIs**, add exactly:
   ```
   http://localhost:8000/api/youtube/oauth2callback
   ```
   (must match `YOUTUBE_REDIRECT_URI` in `backend/.env` exactly, including the
   trailing path — no trailing slash)
5. Click **Create**. Copy the **Client ID** and **Client Secret**.

## 5. Add credentials to `.env`

Edit `backend/.env`:

```env
YOUTUBE_CLIENT_ID=your-client-id.apps.googleusercontent.com
YOUTUBE_CLIENT_SECRET=your-client-secret
YOUTUBE_REDIRECT_URI=http://localhost:8000/api/youtube/oauth2callback
```

Restart the backend after editing `.env`.

## 6. Authorize the app (first time only)

1. With the backend running, log into the dashboard
2. Open a browser tab and hit (while logged in, or use Swagger UI at
   `http://localhost:8000/docs` → `GET /api/youtube/authorize` with your bearer token)
3. That returns an `authorization_url` — open it, sign in with the **test user**
   account you added in step 3, and approve access
4. Google redirects back to `/api/youtube/oauth2callback`, which stores a
   token at `data/youtube_token.json`
5. From then on, uploads just work — no need to re-authorize unless you
   delete that token file or the refresh token expires

## Common errors

### `redirect_uri_mismatch`
The URI Google receives doesn't exactly match one of the **Authorized redirect
URIs** in your OAuth client. Check for `http` vs `https`, trailing slashes,
and `localhost` vs `127.0.0.1` — they must match character-for-character.

### `invalid_client`
`YOUTUBE_CLIENT_ID` or `YOUTUBE_CLIENT_SECRET` in `backend/.env` is wrong or
still the placeholder value. Re-copy them from Google Cloud Console.

### `access_denied`
Either you clicked "Cancel" on the consent screen, or you tried to log in
with a Google account that isn't listed as a test user (step 3.5 above).

### `quota` / `quotaExceeded`
The YouTube Data API has a default daily quota (10,000 units/day). A single
video upload costs ~1,600 units, so you can upload a handful of videos per
day on the free quota. If you hit this, wait until the quota resets (midnight
Pacific time) or request a quota increase in Google Cloud Console.

### Video stuck as "processing" after upload
That's normal — YouTube processes uploaded video server-side. The dashboard
already has the URL; the video will finish processing within a few minutes.
