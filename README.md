# ZynBox — All-in-One Social Media Video & Audio Downloader

A fast, stateless **Django 5 + Django REST Framework** web platform and Android mobile API for downloading HD MP4 videos and MP3/M4A audio from **YouTube, TikTok (No-Watermark), Instagram Reels/Stories, Facebook, X/Twitter, Pinterest, and Reddit**, with built-in **AdSlot** monetization.

## Core Modules

1. **Social Media Video & Audio Downloader (`apps/downloader`)**
   - Main landing page (`/`) styled in dark glassmorphism (`#0b0b0f` + `#ec4899` to `#8b5cf6` gradient accents).
   - Async, rate-limited `POST /api/download/info/` (and `/api/download/extract/`) powered by `adrf` + `yt-dlp`.
   - Direct streaming attachment proxy `GET /api/download/stream/` via `httpx.AsyncClient` with strict CDN domain allowlisting and **zero permanent file storage** on disk.
   - Prioritizes TikTok watermark-free streams and combined Video+Audio MP4 formats (`1080p`, `720p`, `480p`, `360p`) alongside Audio-Only (`MP3`/`M4A`).
2. **Ad Management System (`apps/ads`)**
   - Admin-controlled `AdSlot` model serving `web_top_banner`, `downloader_mid_banner`, `web_bottom_banner`, and the 5-second `downloader_interstitial_gate` modal across Web and Android, with atomic impression/click tracking.
3. **User Accounts & JWT Auth (`apps/users`)**
   - Email-based custom `User` model with `djangorestframework-simplejwt` (register, login, refresh, logout blacklisting, profile, and `is_premium` ad-free flag).
4. **Web Layout & Legal Pages (`apps/web` & `templates/web`)**
   - Glassmorphism layout (`base.html`), landing page (`downloader.html`), Privacy Policy (`/privacy/`), DMCA (`/dmca/`), Terms (`/terms/`), and `seed_zynbox` management command.

## API Endpoints

- **Web Landing Page:** `GET /`
- **Swagger Docs:** `GET /api/docs/` · **ReDoc:** `GET /api/redoc/` · **Health:** `GET /api/health/`
- **Fetch Video Info:** `POST /api/download/info/` (alias: `/api/download/extract/`)
- **Direct File Stream Proxy:** `GET /api/download/stream/?url=...&filename=...&ext=mp4`
- **Supported Platforms:** `GET /api/download/platforms/`
- **Ad Slots:** `GET /api/ads/?placement=banner|interstitial&platform=web|android`, `GET /api/ads/config/`, `POST /api/ads/<id>/track/`
- **Auth:** `POST /api/auth/register/`, `/api/auth/login/`, `/api/auth/logout/`, `/api/auth/token/refresh/`, `GET/PATCH /api/auth/me/`

## Run Locally (Windows PowerShell)

```powershell
cd D:\ZynBox
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

python manage.py migrate
python manage.py seed_zynbox
python manage.py test

# Start ASGI server (recommended for async yt-dlp + direct streaming proxy)
uvicorn zynbox.asgi:application --host 0.0.0.0 --port 8000 --reload
```
