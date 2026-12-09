"""
Stateless yt-dlp video/audio URL extraction service.

Supports YouTube, TikTok (No-Watermark), Instagram Reels/Stories, Facebook,
X/Twitter, Pinterest, and Reddit. Extracts clean metadata, resolutions, and
file sizes in memory without writing any media files to disk.
"""
import asyncio
import logging
import os
from pathlib import Path
import re
import shutil
from urllib.parse import urlparse

from django.conf import settings
import yt_dlp

from .models import SupportedPlatform

logger = logging.getLogger(__name__)

DEFAULT_BROWSER_USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/131.0.0.0 Safari/537.36"
)

# Strict domain allowlist per supported platform (also prevents SSRF)
PLATFORM_DOMAIN_MAP: dict[str, tuple[str, ...]] = {
    SupportedPlatform.YOUTUBE: ("youtube.com", "youtu.be", "youtube-nocookie.com"),
    SupportedPlatform.TIKTOK: ("tiktok.com", "vm.tiktok.com", "vt.tiktok.com"),
    SupportedPlatform.INSTAGRAM: ("instagram.com", "instagr.am"),
    SupportedPlatform.FACEBOOK: ("facebook.com", "fb.watch", "fb.com"),
    SupportedPlatform.TWITTER: ("x.com", "twitter.com", "t.co", "fxtwitter.com", "vxtwitter.com"),
    SupportedPlatform.PINTEREST: ("pinterest.com", "pin.it"),
    SupportedPlatform.REDDIT: ("reddit.com", "redd.it", "v.redd.it"),
}

# Allowed media CDN domains for the streaming download proxy (/api/download/stream/)
ALLOWED_MEDIA_CDN_DOMAINS: tuple[str, ...] = (
    # YouTube / Google Video CDNs
    "googlevideo.com",
    "youtube.com",
    "ytimg.com",
    "ggpht.com",
    # TikTok / ByteDance CDNs
    "tiktokcdn.com",
    "tiktokcdn-us.com",
    "tiktokcdn-eu.com",
    "tiktokv.com",
    "tiktok.com",
    "byteoversea.com",
    "ibytedtos.com",
    "muscdn.com",
    "musical.ly",
    "akamaized.net",
    # Instagram & Facebook / Meta CDNs
    "cdninstagram.com",
    "fbcdn.net",
    "fbsbx.com",
    "facebook.com",
    "instagram.com",
    # X / Twitter CDNs
    "twimg.com",
    "twitter.com",
    "x.com",
    # Pinterest CDNs
    "pinimg.com",
    "pinterest.com",
    # Reddit CDNs
    "v.redd.it",
    "redd.it",
    "redditmedia.com",
    "redditstatic.com",
)


def is_allowed_cdn_url(url: str) -> tuple[bool, str]:
    """Validate that a direct download URL belongs to an allowlisted social media CDN."""
    parsed = urlparse((url or "").strip())
    if parsed.scheme not in {"http", "https"} or not parsed.hostname:
        return False, "A valid http or https media URL is required."
    host = parsed.hostname.lower().rstrip(".")
    for domain in ALLOWED_MEDIA_CDN_DOMAINS:
        if host == domain or host.endswith(f".{domain}"):
            return True, host
    return False, f"Domain '{host}' is not an authorized media CDN."


def get_cdn_request_headers(host: str) -> dict[str, str]:
    """Build upstream HTTP headers so social media CDNs permit streaming."""
    headers = {
        "User-Agent": DEFAULT_BROWSER_USER_AGENT,
        "Accept": "*/*",
        "Accept-Language": "en-US,en;q=0.9",
    }
    h = (host or "").lower()
    if any(k in h for k in ("tiktok", "byteoversea", "ibytedtos", "muscdn", "musical.ly")):
        headers["Referer"] = "https://www.tiktok.com/"
    elif "instagram" in h:
        headers["Referer"] = "https://www.instagram.com/"
    elif "fbcdn" in h or "facebook" in h or "fbsbx" in h:
        headers["Referer"] = "https://www.facebook.com/"
    elif "googlevideo" in h or "youtube" in h:
        headers["Referer"] = "https://www.youtube.com/"
    elif "twimg" in h or "twitter" in h or h == "x.com":
        headers["Referer"] = "https://x.com/"
    elif "pinimg" in h or "pinterest" in h:
        headers["Referer"] = "https://www.pinterest.com/"
    elif "redd.it" in h or "reddit" in h:
        headers["Referer"] = "https://www.reddit.com/"
    return headers


class DownloaderError(Exception):
    """Raised when URL validation or yt-dlp extraction fails."""

    def __init__(self, message: str, status_code: int = 400):
        super().__init__(message)
        self.message = message
        self.status_code = status_code


def detect_supported_platform(url: str) -> str:
    """Validate URL scheme/host and return the canonical platform identifier."""
    parsed = urlparse((url or "").strip())
    if parsed.scheme not in {"http", "https"} or not parsed.hostname:
        raise DownloaderError("A valid http or https URL is required.", status_code=400)

    host = parsed.hostname.lower().rstrip(".")
    for platform, domains in PLATFORM_DOMAIN_MAP.items():
        for domain in domains:
            if host == domain or host.endswith(f".{domain}"):
                return platform

    raise DownloaderError(
        "Unsupported platform URL. Supported platforms: YouTube, TikTok, Instagram, Facebook, X/Twitter, Pinterest, and Reddit.",
        status_code=400,
    )


def find_ffmpeg_binary() -> str | None:
    """
    Dynamically locate ffmpeg at request time:
      1. Standard PATH lookup via shutil.which("ffmpeg").
      2. Windows WinGet (Gyan.FFmpeg) & common install directory fallbacks so
         newly installed WinGet packages work immediately without restarting PATH.
    """
    on_path = shutil.which("ffmpeg")
    if on_path:
        return on_path

    # Windows WinGet & standard local fallback paths
    candidates: list[Path] = []
    local_app_data = os.environ.get("LOCALAPPDATA")
    if local_app_data:
        winget_base = Path(local_app_data) / "Microsoft" / "WinGet"
        candidates.append(winget_base / "Links" / "ffmpeg.exe")
        packages_dir = winget_base / "Packages"
        if packages_dir.is_dir():
            for pkg_dir in sorted(packages_dir.glob("Gyan.FFmpeg*"), reverse=True):
                candidates.extend(pkg_dir.glob("**/bin/ffmpeg.exe"))
                candidates.extend(pkg_dir.glob("**/ffmpeg.exe"))

    user_profile = os.environ.get("USERPROFILE")
    if user_profile:
        candidates.append(Path(user_profile) / "scoop" / "shims" / "ffmpeg.exe")

    candidates.extend(
        [
            Path("C:/ffmpeg/bin/ffmpeg.exe"),
            Path("C:/ProgramData/chocolatey/bin/ffmpeg.exe"),
        ]
    )

    for candidate in candidates:
        try:
            if candidate.is_file():
                return str(candidate)
        except OSError:
            continue
    return None


def is_ffmpeg_available() -> bool:
    """Dynamically check at request time whether ffmpeg is available."""
    return find_ffmpeg_binary() is not None


def compute_standard_quality(
    width: int | None,
    height: int | None,
    format_note: str | None = None,
    tbr: float | None = None,
    has_video: bool = True,
) -> tuple[str, int]:
    """
    Compute a clean, standard resolution label using short_side = min(width, height)
    so vertical Reels/Shorts/TikToks (e.g. 1080x1920 or 720x1270) display
    '1080p Full HD' or '720p HD' instead of '1920p' or '1270p'.

    Returns (label, numeric_tier).
    """
    if not has_video:
        return "Audio", 0

    w = int(width) if width and int(width) > 0 else 0
    h = int(height) if height and int(height) > 0 else 0
    short_side = min(w, h) if (w and h) else (h or w)

    # Fallback: parse explicit resolution digits from format_note (e.g. "720p", "1080p60")
    if short_side <= 0 and format_note:
        match = re.search(r"(\d{3,4})p", str(format_note).lower())
        if match:
            short_side = int(match.group(1))

    if short_side >= 2160:
        return "2160p 4K", 2160
    if short_side >= 1440:
        return "1440p 2K", 1440
    if short_side >= 1080:
        return "1080p Full HD", 1080
    if short_side >= 720:
        return "720p HD", 720
    if short_side >= 480:
        return "480p SD", 480
    if short_side >= 360:
        return "360p", 360
    if short_side > 0:
        return f"{short_side}p", short_side

    # Progressive stream with missing dimensions: never label as "audio"
    note_lower = str(format_note or "").lower()
    if "hd" in note_lower or (tbr and float(tbr) >= 1500):
        return "720p HD", 720
    return "SD", 480


def format_filesize(num_bytes: int | None) -> str | None:
    """Convert raw byte size into human-readable string (e.g. '14.60 MB')."""
    if not num_bytes or num_bytes <= 0:
        return None
    size = float(num_bytes)
    for unit in ("B", "KB", "MB", "GB"):
        if size < 1024.0:
            return f"{size:.2f} {unit}" if unit != "B" else f"{int(size)} B"
        size /= 1024.0
    return f"{size:.2f} TB"


def _is_watermarked_format(fmt: dict, platform: str) -> bool:
    """Detect watermarked streams (especially TikTok download_addr streams)."""
    if platform != SupportedPlatform.TIKTOK:
        return False
    format_id = str(fmt.get("format_id") or "").lower()
    format_note = str(fmt.get("format_note") or "").lower()
    url = str(fmt.get("url") or "").lower()
    return (
        "watermark" in format_id
        or "watermark" in format_note
        or "download_addr" in format_id
        or "wm" in format_id.split("-")
        or "/playwm/" in url
    )


def _estimate_filesize(fmt: dict, duration: float | None) -> int | None:
    size = fmt.get("filesize") or fmt.get("filesize_approx")
    if size:
        return int(size)
    tbr = fmt.get("tbr")
    if tbr and duration and duration > 0:
        return int((float(tbr) * 125.0) * float(duration))
    return None


PLATFORM_REFERER_MAP: dict[str, str] = {
    SupportedPlatform.YOUTUBE: "https://www.youtube.com/",
    SupportedPlatform.TIKTOK: "https://www.tiktok.com/",
    SupportedPlatform.INSTAGRAM: "https://www.instagram.com/",
    SupportedPlatform.FACEBOOK: "https://www.facebook.com/",
    SupportedPlatform.TWITTER: "https://x.com/",
    SupportedPlatform.PINTEREST: "https://www.pinterest.com/",
    SupportedPlatform.REDDIT: "https://www.reddit.com/",
}


def _build_ydl_options(platform: str) -> dict:
    """Configure yt-dlp to extract metadata & direct URLs with reliable headers & referer."""
    http_headers = {
        "User-Agent": DEFAULT_BROWSER_USER_AGENT,
        "Accept-Language": "en-US,en;q=0.9",
    }
    referer = PLATFORM_REFERER_MAP.get(platform)
    if referer:
        http_headers["Referer"] = referer

    opts = {
        "quiet": True,
        "no_warnings": True,
        "skip_download": True,
        "noplaylist": True,
        "cachedir": False,
        "extract_flat": False,
        "socket_timeout": 15,
        "nocheckcertificate": False,
        "geo_bypass": True,
        "http_headers": http_headers,
    }
    if platform == SupportedPlatform.TIKTOK:
        opts["extractor_args"] = {"tiktok": {"api_hostname": ["api22-normal-c-useast2a.tiktokv.com"]}}
    return opts


def extract_media_sync(url: str, platform: str, prefer_no_watermark: bool = True) -> dict:
    """
    Synchronous yt-dlp extraction designed to run inside a worker thread.
    Never downloads or stores files on the filesystem.
    """
    ydl_opts = _build_ydl_options(platform)
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
    except yt_dlp.utils.DownloadError as exc:
        logger.warning("yt-dlp failed for %s (%s): %s", platform, url, exc)
        raise DownloaderError(
            "Unable to fetch media from this URL. The post may be private, deleted, age-restricted, or region-locked.",
            status_code=422,
        ) from exc
    except Exception as exc:
        logger.exception("Unexpected yt-dlp error for %s", url)
        raise DownloaderError(f"Extraction failed: {exc}", status_code=502) from exc

    if not info:
        raise DownloaderError("No downloadable media metadata was returned.", status_code=422)

    if "entries" in info and info["entries"]:
        first_entry = next((entry for entry in info["entries"] if entry), None)
        if first_entry:
            info = first_entry

    duration = info.get("duration")
    raw_formats = info.get("formats") or []
    if not raw_formats and info.get("url"):
        raw_formats = [info]

    video_formats = []
    audio_formats = []

    for fmt in raw_formats:
        direct_url = fmt.get("url")
        if not direct_url:
            continue

        protocol = (fmt.get("protocol") or "").lower()
        if protocol in {"mhtml", "storyboard"}:
            continue

        vcodec = fmt.get("vcodec") or "none"
        acodec = fmt.get("acodec") or "none"
        has_video = vcodec != "none"
        has_audio = acodec != "none"

        if not has_video and not has_audio:
            if fmt.get("height") or (fmt.get("ext") in {"mp4", "webm", "mov"}):
                has_video = True
                has_audio = True
            elif fmt.get("ext") in {"m4a", "mp3", "opus", "aac", "ogg"}:
                has_audio = True

        watermarked = _is_watermarked_format(fmt, platform)
        filesize_bytes = _estimate_filesize(fmt, duration)
        height = fmt.get("height")
        width = fmt.get("width")
        ext = (fmt.get("ext") or "mp4").lower()
        tbr = fmt.get("tbr")
        resolution, quality_tier = compute_standard_quality(
            width=width,
            height=height,
            format_note=fmt.get("format_note") or fmt.get("resolution"),
            tbr=tbr,
            has_video=has_video,
        )

        if has_video and has_audio:
            stream_kind = "combined"
            format_label = f"{resolution} {ext.upper()} (Video + Audio)"
        elif has_video:
            stream_kind = "video_only"
            format_label = f"{resolution} {ext.upper()} (Video Only)"
        else:
            stream_kind = "audio_only"
            kbps = f"{int(round(tbr))}kbps " if tbr else ""
            format_label = f"{kbps}{ext.upper()} Audio"

        item = {
            "source_url": url,
            "format_id": str(fmt.get("format_id") or ""),
            "ext": ext,
            "resolution": resolution,
            "quality_tier": quality_tier,
            "stream_kind": stream_kind,
            "format_label": format_label,
            "width": width,
            "height": height,
            "fps": fmt.get("fps"),
            "tbr_kbps": tbr,
            "filesize_bytes": filesize_bytes,
            "filesize_human": format_filesize(filesize_bytes),
            "vcodec": vcodec,
            "acodec": acodec,
            "has_video": has_video,
            "has_audio": has_audio,
            "can_merge_audio": False,
            "audio_url": None,
            "audio_format_id": None,
            "merge_format_spec": None,
            "is_watermarked": watermarked,
            "protocol": protocol or "https",
            "download_url": direct_url,
        }

        if has_video:
            video_formats.append(item)
        elif has_audio:
            audio_formats.append(item)

    if prefer_no_watermark:
        non_watermarked = [f for f in video_formats if not f["is_watermarked"]]
        if non_watermarked:
            video_formats = non_watermarked

    # Deduplicate audio formats cleanly (prefer m4a/mp3, known filesize, highest bitrate)
    audio_formats.sort(
        key=lambda f: (
            1 if f["ext"] in {"m4a", "mp3"} else 0,
            1 if f["filesize_bytes"] else 0,
            1 if "m3u8" not in f["protocol"] else 0,
            f["tbr_kbps"] or 0,
        ),
        reverse=True,
    )
    deduped_audio: list[dict] = []
    seen_audio_keys: set[tuple] = set()
    for af in audio_formats:
        kbps_bucket = int(round((af["tbr_kbps"] or 0) / 32.0)) * 32
        key = (af["ext"], kbps_bucket)
        if key in seen_audio_keys:
            continue
        seen_audio_keys.add(key)
        deduped_audio.append(af)
    audio_formats = deduped_audio[:6]

    best_audio = audio_formats[0] if audio_formats else None
    ffmpeg_ready = is_ffmpeg_available()

    # Deduplicate video formats so identical resolutions/containers are not repeated
    def _video_rank(f: dict) -> tuple:
        is_direct = 1 if "m3u8" not in (f["protocol"] or "") else 0
        has_size = 1 if f["filesize_bytes"] else 0
        is_h264 = 1 if any(c in (f["vcodec"] or "").lower() for c in ("avc1", "h264")) else 0
        return (
            1 if (f["has_video"] and f["has_audio"]) else 0,
            is_direct,
            has_size,
            1 if f["ext"] == "mp4" else 0,
            is_h264,
            f["fps"] or 0,
            f["tbr_kbps"] or 0,
        )

    # First keep the single best candidate per (resolution, ext, has_audio)
    best_by_key: dict[tuple, dict] = {}
    for vf in video_formats:
        key = (vf["resolution"], vf["ext"], vf["has_audio"])
        existing = best_by_key.get(key)
        if existing is None or _video_rank(vf) > _video_rank(existing):
            best_by_key[key] = vf

    # Drop video-only duplicates whenever a combined (Video + Audio) stream already exists for the same (resolution, ext)
    deduped_videos: list[dict] = []
    for (res, ext, has_aud), vf in best_by_key.items():
        if not has_aud and (res, ext, True) in best_by_key:
            continue
        # When ffmpeg is installed & audio exists, treat adaptive video-only streams as merged Video + Audio
        is_video_only = (not vf["has_audio"]) or (vf["acodec"] == "none")
        if is_video_only and ffmpeg_ready:
            if best_audio and best_audio.get("download_url") and best_audio.get("format_id") and vf.get("format_id"):
                vf["can_merge_audio"] = True
                vf["audio_url"] = best_audio["download_url"]
                vf["audio_format_id"] = best_audio["format_id"]
                vf["merge_format_spec"] = f"{vf['format_id']}+{best_audio['format_id']}"
                vf["stream_kind"] = "merged"
                vf["format_label"] = f"{vf['resolution']} MP4 (Video + Audio)"
                if vf["filesize_bytes"] and best_audio.get("filesize_bytes"):
                    merged_bytes = vf["filesize_bytes"] + best_audio["filesize_bytes"]
                    vf["filesize_bytes"] = merged_bytes
                    vf["filesize_human"] = format_filesize(merged_bytes)
            else:
                # Never emit unmergeable "Video Only" rows when ffmpeg is installed
                continue
        deduped_videos.append(vf)

    # When ffmpeg is installed and merged MP4 duplicates another container at the same resolution (e.g. webm + mp4), keep best 1 per resolution
    if ffmpeg_ready:
        by_resolution: dict[str, dict] = {}
        for vf in deduped_videos:
            existing = by_resolution.get(vf["resolution"])
            if existing is None:
                by_resolution[vf["resolution"]] = vf
            else:
                # Prefer native Video+Audio MP4 or H.264 MP4 merge with known file size
                cand_score = (
                    1 if vf["ext"] == "mp4" else 0,
                    1 if vf["has_audio"] else 0,
                    1 if any(c in (vf["vcodec"] or "").lower() for c in ("avc1", "h264")) else 0,
                    1 if vf["filesize_bytes"] else 0,
                    vf["tbr_kbps"] or 0,
                )
                prev_score = (
                    1 if existing["ext"] == "mp4" else 0,
                    1 if existing["has_audio"] else 0,
                    1 if any(c in (existing["vcodec"] or "").lower() for c in ("avc1", "h264")) else 0,
                    1 if existing["filesize_bytes"] else 0,
                    existing["tbr_kbps"] or 0,
                )
                if cand_score > prev_score:
                    by_resolution[vf["resolution"]] = vf
        deduped_videos = list(by_resolution.values())

    deduped_videos.sort(
        key=lambda f: (
            1 if (f["has_audio"] or f["can_merge_audio"]) else 0,
            f["quality_tier"],
            1 if f["ext"] == "mp4" else 0,
            1 if f["filesize_bytes"] else 0,
            f["tbr_kbps"] or 0,
        ),
        reverse=True,
    )
    video_formats = deduped_videos

    best_video = next((f for f in video_formats if f["has_audio"] or f["can_merge_audio"]), None) or (
        video_formats[0] if video_formats else None
    )

    return {
        "platform": platform,
        "source_url": url,
        "id": info.get("id") or "",
        "title": info.get("title") or "Untitled Video",
        "uploader": info.get("uploader") or info.get("channel") or "",
        "duration_seconds": int(duration) if duration else None,
        "thumbnail": info.get("thumbnail") or "",
        "watermark_removed": prefer_no_watermark and all(not f["is_watermarked"] for f in video_formats),
        "ffmpeg_available": ffmpeg_ready,
        "best_video_url": best_video["download_url"] if best_video else None,
        "best_audio_url": best_audio["download_url"] if best_audio else None,
        "video_formats": video_formats,
        "audio_formats": audio_formats,
        "http_headers": info.get("http_headers") or {},
    }


async def extract_media_async(url: str, prefer_no_watermark: bool = True) -> dict:
    """
    Async wrapper that validates the platform and runs yt-dlp in a bounded
    background thread with a hard timeout so Django's ASGI event loop never blocks.
    """
    platform = detect_supported_platform(url)
    timeout = int(getattr(settings, "DOWNLOADER_TIMEOUT_SECONDS", 25))
    try:
        return await asyncio.wait_for(
            asyncio.to_thread(extract_media_sync, url, platform, prefer_no_watermark),
            timeout=timeout,
        )
    except asyncio.TimeoutError as exc:
        logger.warning("yt-dlp extraction timed out after %ss for %s", timeout, url)
        raise DownloaderError(
            f"Extraction timed out after {timeout} seconds. Please try again.",
            status_code=504,
        ) from exc


FORMAT_SPEC_RE = re.compile(r"^[A-Za-z0-9_.-]+\+[A-Za-z0-9_.-]+$")
FORMAT_SELECTOR_RE = re.compile(r"^[A-Za-z0-9_.-]+(\+[A-Za-z0-9_.-]+)?$")


def validate_merge_format_spec(format_spec: str) -> str:
    """Validate format_id+best_audio_id format selector strictly."""
    spec = (format_spec or "").strip()
    if not FORMAT_SPEC_RE.match(spec):
        raise DownloaderError("Invalid merge format_spec. Expected '<video_format_id>+<audio_format_id>'.", status_code=400)
    return spec


def validate_format_selector(format_selector: str) -> str:
    """Validate a single format_id OR merged format_id+audio_id selector strictly."""
    spec = (format_selector or "").strip()
    if not FORMAT_SELECTOR_RE.match(spec):
        raise DownloaderError("Invalid format_id selector.", status_code=400)
    return spec


def download_via_ytdlp_sync(
    source_url: str,
    platform: str,
    format_selector: str | None,
    output_dir: str,
    prefer_audio_only: bool = False,
) -> Path:
    """
    Download a single format_id or merged format_id+audio_id directly via yt-dlp
    using yt-dlp's built-in session cookies, platform Referer, and desktop User-Agent
    into a caller-managed temporary directory (deleted immediately after streaming).
    """
    selector = (format_selector or "").strip()
    is_merged = "+" in selector
    ffmpeg_bin = find_ffmpeg_binary()

    if is_merged and not ffmpeg_bin:
        raise DownloaderError("ffmpeg is required to merge video and audio.", status_code=503)

    ydl_opts = _build_ydl_options(platform)
    ydl_opts.update(
        {
            "skip_download": False,
            "outtmpl": str(Path(output_dir) / "media.%(ext)s"),
        }
    )
    if ffmpeg_bin:
        ydl_opts["ffmpeg_location"] = ffmpeg_bin

    if is_merged:
        ydl_opts["format"] = selector
        ydl_opts["merge_output_format"] = "mp4"
        ydl_opts["postprocessor_args"] = {
            "merger": ["-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart"],
        }
    elif selector:
        fallback = "bestaudio/best" if prefer_audio_only else "best[ext=mp4]/best"
        ydl_opts["format"] = f"{selector}/{fallback}"
    else:
        ydl_opts["format"] = "bestaudio/best" if prefer_audio_only else "best[ext=mp4]/best"

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.extract_info(source_url, download=True)
    except yt_dlp.utils.DownloadError as exc:
        logger.warning("yt-dlp download failed for %s (%s): %s", source_url, selector, exc)
        raise DownloaderError(
            "Unable to download this media via source platform. The post may be private or expired.",
            status_code=502,
        ) from exc

    files = [p for p in Path(output_dir).iterdir() if p.is_file() and not p.name.endswith(".part")]
    if not files:
        raise DownloaderError("Downloaded media file was not created.", status_code=502)

    if is_merged:
        mp4_files = [p for p in files if p.suffix.lower() == ".mp4"]
        if mp4_files:
            return mp4_files[0]

    # Pick largest output file if multiple artifacts exist
    files.sort(key=lambda p: p.stat().st_size, reverse=True)
    return files[0]


def merge_media_to_mp4_sync(source_url: str, platform: str, format_spec: str, output_dir: str) -> Path:
    """
    Download and merge `format_id+best_audio_id` into a single seekable .mp4 inside
    a caller-managed temporary directory (deleted immediately after streaming).
    """
    return download_via_ytdlp_sync(
        source_url=source_url,
        platform=platform,
        format_selector=format_spec,
        output_dir=output_dir,
        prefer_audio_only=False,
    )
