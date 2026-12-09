"""Async, rate-limited DRF views for extracting and streaming social media video/audio downloads."""
import asyncio
import hashlib
import logging
import mimetypes
from pathlib import Path
import re
import shutil
import tempfile
import time
from urllib.parse import urljoin
import uuid

from adrf.views import APIView as AsyncAPIView
from asgiref.sync import sync_to_async
from django.conf import settings
from django.core.cache import cache
from django.http import FileResponse, Http404, JsonResponse, StreamingHttpResponse
from django.shortcuts import get_object_or_404, render
from drf_spectacular.utils import OpenApiParameter, extend_schema
import httpx
from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from .cleanup import cleanup_stale_temp_files
from .models import DownloadHistory, ExtractionLog
from .seo import HOME_SEO, PLATFORM_SEO_PAGES, build_jsonld_schema
from .serializers import (
    DownloadHistorySerializer,
    ExtractRequestSerializer,
    ExtractResponseSerializer,
)
from .services import (
    PLATFORM_DOMAIN_MAP,
    DownloaderError,
    detect_supported_platform,
    download_via_ytdlp_sync,
    extract_media_async,
    find_ffmpeg_binary,
    get_cdn_request_headers,
    is_allowed_cdn_url,
    is_ffmpeg_available,
    merge_media_to_mp4_sync,
    validate_format_selector,
    validate_merge_format_spec,
)
from .throttles import (
    DownloaderAnonRateThrottle,
    DownloaderIPRateThrottle,
    DownloaderUserRateThrottle,
)

logger = logging.getLogger(__name__)

MAX_PROXY_REDIRECTS = 5
SAFE_EXTENSIONS = {"mp4", "webm", "m4a", "mp3", "opus", "ogg", "mov", "mkv", "aac"}
PREPARED_TOKEN_RE = re.compile(r"^[a-f0-9]{32}$")
PREPARED_CACHE_PREFIX = "zynbox:prepared:"
PREPARED_CACHE_TTL = 300  # 5 minutes
STALE_TEMP_MAX_AGE_SECONDS = 900  # 15 minutes


class _AutoCleanupFile:
    """File-like wrapper for Django FileResponse that deletes its temp dir upon close."""

    def __init__(self, path: Path, tmpdir: str):
        self.name = str(path)
        self._fh = open(path, "rb")
        self._tmpdir = tmpdir
        self._closed = False

    def read(self, size: int = -1):
        return self._fh.read(size)

    def seek(self, offset: int, whence: int = 0):
        return self._fh.seek(offset, whence)

    def tell(self) -> int:
        return self._fh.tell()

    def close(self):
        if not self._closed:
            self._closed = True
            try:
                self._fh.close()
            finally:
                shutil.rmtree(self._tmpdir, ignore_errors=True)

    def __del__(self):
        try:
            self.close()
        except Exception:
            pass


def _build_temp_file_response(file_path: Path, tmpdir: str, download_filename: str) -> FileResponse:
    """Stream a temporary media file via Django FileResponse and auto-clean tmpdir after closing."""
    content_type, _ = mimetypes.guess_type(download_filename)
    if not content_type:
        content_type = "video/mp4" if download_filename.endswith(".mp4") else "application/octet-stream"

    wrapped_file = _AutoCleanupFile(file_path, tmpdir)
    response = FileResponse(
        wrapped_file,
        as_attachment=True,
        filename=download_filename,
        content_type=content_type,
    )
    response["Content-Length"] = str(file_path.stat().st_size)
    response["X-Content-Type-Options"] = "nosniff"
    response["Cache-Control"] = "no-store"
    return response


def _cleanup_stale_prepared_dirs() -> None:
    """Remove abandoned zynbox_* temp folders older than 15 minutes."""
    cleanup_stale_temp_files(max_age_seconds=STALE_TEMP_MAX_AGE_SECONDS)


def _get_client_ip(request) -> str | None:
    forwarded = request.META.get("HTTP_X_FORWARDED_FOR")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR")


def _sanitize_download_filename(raw_name: str | None, ext: str | None) -> str:
    """Build a safe ASCII filename defaulting to ZynBox_video.mp4."""
    clean_ext = re.sub(r"[^a-z0-9]", "", (ext or "mp4").lower())
    if clean_ext not in SAFE_EXTENSIONS:
        clean_ext = "mp4"

    if not raw_name:
        return f"ZynBox_video.{clean_ext}"

    # Strip existing extension if already appended
    base = re.sub(r"\.[a-zA-Z0-9]{2,5}$", "", raw_name.strip())
    base = re.sub(r"[^A-Za-z0-9 _-]+", "", base).strip()
    base = re.sub(r"\s+", "_", base)[:80]
    if not base:
        base = "ZynBox_video"
    elif not base.lower().startswith("zynbox"):
        base = f"ZynBox_{base}"
    return f"{base}.{clean_ext}"


def _render_downloader_seo_page(request, seo_cfg: dict):
    """Render the shared downloader widget with tailored SEO metadata, instructions, guides, FAQs, and JSON-LD."""
    breadcrumbs = None
    if seo_cfg.get("platform_key"):
        breadcrumbs = [
            ("Home", "/"),
            ("Supported Platforms", "/platforms/"),
            (seo_cfg["h1_full"], f"/{seo_cfg['slug']}/"),
        ]

    jsonld = build_jsonld_schema(
        request,
        name=seo_cfg["title"],
        description=seo_cfg["description"],
        faqs=seo_cfg.get("faqs"),
        features=seo_cfg.get("features"),
        breadcrumbs=breadcrumbs,
    )
    return render(
        request,
        "web/downloader.html",
        {
            "active_nav": seo_cfg.get("nav_key", "downloader"),
            "page_title": seo_cfg["h1_full"],
            "seo": seo_cfg,
            "breadcrumbs": breadcrumbs,
            "jsonld_schema": jsonld,
            "active_platform": seo_cfg.get("platform_key"),
        },
    )


def downloader_page_view(request):
    """Main Landing Page (/) — ZynBox All-in-One Social Media Video & Audio Downloader."""
    return _render_downloader_seo_page(request, HOME_SEO)


def platform_downloader_view(request, platform_key: str):
    """Dedicated high-intent SEO landing pages for TikTok, Instagram, YouTube, Facebook, and X/Twitter."""
    seo_cfg = PLATFORM_SEO_PAGES.get(platform_key)
    if not seo_cfg:
        raise Http404("Unsupported downloader landing page.")
    return _render_downloader_seo_page(request, seo_cfg)


class VideoExtractView(AsyncAPIView):
    """
    POST /api/download/info/  (alias: /api/download/extract/)

    Async, rate-limited endpoint that extracts direct video/audio download URLs,
    resolutions, and file sizes via yt-dlp without storing any media files on disk.
    """

    permission_classes = [permissions.AllowAny]
    throttle_classes = [DownloaderIPRateThrottle, DownloaderAnonRateThrottle, DownloaderUserRateThrottle]

    @extend_schema(
        request=ExtractRequestSerializer,
        responses={200: ExtractResponseSerializer},
        summary="Extract direct video & audio download URLs",
        description=(
            "Accepts public URLs from YouTube, TikTok, Instagram, and Facebook. "
            "Returns direct stream/download URLs (watermark-free where supported), "
            "available resolutions, and estimated file sizes without saving files on the server."
        ),
    )
    async def post(self, request):
        serializer = ExtractRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        url = serializer.validated_data["url"]
        prefer_no_watermark = serializer.validated_data["prefer_no_watermark"]
        include_audio_only = serializer.validated_data["include_audio_only"]
        platform = detect_supported_platform(url)

        ffmpeg_ready = is_ffmpeg_available()
        cache_hash = hashlib.sha256(
            f"{url}|{prefer_no_watermark}|ffmpeg={ffmpeg_ready}".encode("utf-8")
        ).hexdigest()
        cache_key = f"zynbox:downloader:{cache_hash}"

        user = request.user if (request.user and request.user.is_authenticated) else None

        cached_result = await cache.aget(cache_key)
        if cached_result is not None:
            if user is not None:
                await sync_to_async(DownloadHistory.record_for_user)(
                    user,
                    url=url,
                    title=cached_result.get("title") or "Untitled Video",
                    thumbnail_url=cached_result.get("thumbnail") or "",
                    platform=platform,
                )
            payload = dict(cached_result)
            if not include_audio_only:
                payload["audio_formats"] = []
            payload["cached"] = True
            return Response(payload, status=status.HTTP_200_OK)

        client_ip = _get_client_ip(request)

        try:
            result = await extract_media_async(url=url, prefer_no_watermark=prefer_no_watermark)
        except DownloaderError as exc:
            await ExtractionLog.objects.acreate(
                user=user,
                platform=platform,
                source_url=url,
                success=False,
                error_message=exc.message[:500],
                client_ip=client_ip,
            )
            return Response(
                {"success": False, "error": exc.message},
                status=exc.status_code,
            )

        ttl = int(getattr(settings, "DOWNLOADER_CACHE_TTL", 300))
        await cache.aset(cache_key, result, timeout=ttl)

        await ExtractionLog.objects.acreate(
            user=user,
            platform=platform,
            source_url=url,
            media_title=(result.get("title") or "")[:300],
            success=True,
            client_ip=client_ip,
        )

        if user is not None:
            await sync_to_async(DownloadHistory.record_for_user)(
                user,
                url=url,
                title=result.get("title") or "Untitled Video",
                thumbnail_url=result.get("thumbnail") or "",
                platform=platform,
            )

        payload = dict(result)
        if not include_audio_only:
            payload["audio_formats"] = []
        payload["cached"] = False
        return Response(payload, status=status.HTTP_200_OK)


class VideoPrepareMergeView(AsyncAPIView):
    """
    POST /api/download/prepare/

    Pre-warms a yt-dlp download (single format_id for TikTok/Instagram/Facebook/etc.
    OR merged format_id+audio_id via ffmpeg) into a temporary file during the 5-second
    interstitial countdown so the browser download starts instantaneously with zero 403s.
    """

    permission_classes = [permissions.AllowAny]
    throttle_classes = [DownloaderIPRateThrottle, DownloaderAnonRateThrottle, DownloaderUserRateThrottle]

    async def post(self, request):
        source_url = (request.data.get("source_url") or "").strip()
        format_spec = (request.data.get("format_spec") or "").strip()
        format_id = (request.data.get("format_id") or "").strip()
        raw_filename = (request.data.get("filename") or "").strip()
        requested_ext = (request.data.get("ext") or "").strip().lower()
        is_audio = bool(request.data.get("is_audio", False))

        selector = format_spec or format_id
        if not source_url or not selector:
            return JsonResponse(
                {"success": False, "error": "Both 'source_url' and 'format_id' (or 'format_spec') are required."},
                status=400,
            )

        is_merged = "+" in selector
        if is_merged and not is_ffmpeg_available():
            return JsonResponse(
                {"success": False, "error": "ffmpeg is not available on this server to merge audio and video."},
                status=503,
            )

        try:
            platform = detect_supported_platform(source_url)
            safe_selector = (
                validate_merge_format_spec(selector) if is_merged else validate_format_selector(selector)
            )
        except DownloaderError as exc:
            return JsonResponse({"success": False, "error": exc.message}, status=exc.status_code)

        # Clean up any abandoned temp directories from previous sessions
        await asyncio.to_thread(_cleanup_stale_prepared_dirs)

        tmpdir = tempfile.mkdtemp(prefix="zynbox_prep_")
        try:
            if is_merged:
                downloaded_path = await asyncio.wait_for(
                    asyncio.to_thread(merge_media_to_mp4_sync, source_url, platform, safe_selector, tmpdir),
                    timeout=120,
                )
            else:
                downloaded_path = await asyncio.wait_for(
                    asyncio.to_thread(
                        download_via_ytdlp_sync,
                        source_url,
                        platform,
                        safe_selector,
                        tmpdir,
                        is_audio,
                    ),
                    timeout=120,
                )
        except asyncio.TimeoutError:
            shutil.rmtree(tmpdir, ignore_errors=True)
            return JsonResponse(
                {"success": False, "error": "Download preparation timed out. Please try a lower resolution."},
                status=504,
            )
        except DownloaderError as exc:
            shutil.rmtree(tmpdir, ignore_errors=True)
            return JsonResponse({"success": False, "error": exc.message}, status=exc.status_code)
        except Exception as exc:
            shutil.rmtree(tmpdir, ignore_errors=True)
            logger.exception("Unexpected error during prepare download")
            return JsonResponse({"success": False, "error": f"Prepare failed: {exc}"}, status=502)

        token = uuid.uuid4().hex
        actual_ext = downloaded_path.suffix.lstrip(".").lower() or requested_ext or "mp4"
        final_ext = "mp4" if is_merged else actual_ext
        safe_filename = _sanitize_download_filename(raw_filename, final_ext)
        file_size = downloaded_path.stat().st_size

        await cache.aset(
            f"{PREPARED_CACHE_PREFIX}{token}",
            {
                "file_path": str(downloaded_path),
                "tmpdir": tmpdir,
                "filename": safe_filename,
            },
            timeout=PREPARED_CACHE_TTL,
        )

        return JsonResponse(
            {
                "ready": True,
                "token": token,
                "filename": safe_filename,
                "filesize_bytes": file_size,
                "download_url": f"/api/download/stream/?token={token}",
            },
            status=200,
        )


class VideoStreamProxyView(AsyncAPIView):
    """
    GET /api/download/stream/?url=<cdn_url>&filename=<name>&ext=<mp4|m4a>

    Stateless streaming download proxy that validates the target media URL
    against allowlisted social media CDN domains, streams chunks directly via
    httpx.AsyncClient without saving files to disk, and forces browser download
    via Content-Disposition: attachment.
    """

    permission_classes = [permissions.AllowAny]
    throttle_classes = [DownloaderAnonRateThrottle, DownloaderUserRateThrottle]

    @extend_schema(
        parameters=[
            OpenApiParameter(name="token", required=False, type=str, description="Pre-warmed download token from /api/download/prepare/."),
            OpenApiParameter(name="source_url", required=False, type=str, description="Original social page URL for session-backed yt-dlp download."),
            OpenApiParameter(name="format_id", required=False, type=str, description="Selected yt-dlp format_id."),
            OpenApiParameter(name="format_spec", required=False, type=str, description="Merged format spec (e.g. 137+140) when ffmpeg is available."),
            OpenApiParameter(name="url", required=False, type=str, description="Direct social media CDN URL (falls back to yt-dlp on HTTP 403)."),
            OpenApiParameter(name="audio_url", required=False, type=str, description="Optional audio CDN URL to merge via ffmpeg."),
            OpenApiParameter(name="filename", required=False, type=str, description="Optional filename prefix."),
            OpenApiParameter(name="ext", required=False, type=str, description="File extension (e.g. mp4, m4a, webm)."),
        ],
        summary="Stream media file via yt-dlp FileResponse (zero 403) or direct CDN proxy with automatic 403 fallback",
    )
    async def get(self, request):
        token = (request.query_params.get("token") or "").strip()
        if token:
            if not PREPARED_TOKEN_RE.match(token):
                return JsonResponse({"success": False, "error": "Invalid download token."}, status=400)
            entry = await cache.aget(f"{PREPARED_CACHE_PREFIX}{token}")
            if not entry:
                return JsonResponse(
                    {"success": False, "error": "Prepared download link expired. Please click Download again."},
                    status=410,
                )
            file_path = Path(entry["file_path"])
            tmpdir = entry["tmpdir"]
            if not file_path.is_file():
                await cache.adelete(f"{PREPARED_CACHE_PREFIX}{token}")
                return JsonResponse({"success": False, "error": "Prepared file no longer exists."}, status=410)

            await cache.adelete(f"{PREPARED_CACHE_PREFIX}{token}")
            return _build_temp_file_response(file_path, tmpdir, entry["filename"])

        target_url = (request.query_params.get("url") or "").strip()
        audio_url = (request.query_params.get("audio_url") or "").strip()
        source_url = (request.query_params.get("source_url") or "").strip()
        format_spec = (request.query_params.get("format_spec") or "").strip()
        format_id = (request.query_params.get("format_id") or "").strip()
        force_direct = (request.query_params.get("direct") or "").lower() in {"1", "true"}
        is_audio = (request.query_params.get("is_audio") or "").lower() in {"1", "true"}

        # Path 1: Primary session-backed yt-dlp download via source_url + (format_spec or format_id)
        selector = format_spec or format_id
        if source_url and selector and not force_direct:
            is_merged = "+" in selector
            if not is_merged or is_ffmpeg_available():
                try:
                    platform = detect_supported_platform(source_url)
                    safe_selector = (
                        validate_merge_format_spec(selector) if is_merged else validate_format_selector(selector)
                    )
                except DownloaderError as exc:
                    return JsonResponse({"success": False, "error": exc.message}, status=exc.status_code)
                return await self._stream_ytdlp_file(
                    source_url=source_url,
                    platform=platform,
                    format_selector=safe_selector,
                    raw_filename=request.query_params.get("filename"),
                    requested_ext=request.query_params.get("ext"),
                    is_audio=is_audio,
                )

        if not target_url:
            if source_url:
                try:
                    platform = detect_supported_platform(source_url)
                except DownloaderError as exc:
                    return JsonResponse({"success": False, "error": exc.message}, status=exc.status_code)
                return await self._stream_ytdlp_file(
                    source_url=source_url,
                    platform=platform,
                    format_selector=None,
                    raw_filename=request.query_params.get("filename"),
                    requested_ext=request.query_params.get("ext"),
                    is_audio=is_audio,
                )
            return JsonResponse({"success": False, "error": "Query parameter 'source_url' or 'url' is required."}, status=400)

        allowed, host_or_err = is_allowed_cdn_url(target_url)
        if not allowed:
            return JsonResponse({"success": False, "error": host_or_err}, status=403)

        # Path 2: Direct ffmpeg pipe merge when both video & audio CDN URLs are provided
        if audio_url and is_ffmpeg_available():
            audio_allowed, audio_host_or_err = is_allowed_cdn_url(audio_url)
            if not audio_allowed:
                return JsonResponse({"success": False, "error": f"Audio URL blocked: {audio_host_or_err}"}, status=403)
            return await self._stream_ffmpeg_merged(
                video_url=target_url,
                video_host=host_or_err,
                audio_url=audio_url,
                audio_host=audio_host_or_err,
                raw_filename=request.query_params.get("filename"),
            )

        download_filename = _sanitize_download_filename(
            request.query_params.get("filename"),
            request.query_params.get("ext"),
        )

        timeout = httpx.Timeout(connect=15.0, read=60.0, write=30.0, pool=15.0)
        client = httpx.AsyncClient(timeout=timeout, follow_redirects=False)

        upstream = None
        current_url = target_url
        current_host = host_or_err

        try:
            # Manually follow redirects so EVERY redirect hop is verified against the CDN allowlist
            for _ in range(MAX_PROXY_REDIRECTS + 1):
                headers = get_cdn_request_headers(current_host)
                req = client.build_request("GET", current_url, headers=headers)
                upstream = await client.send(req, stream=True)

                if upstream.status_code in {301, 302, 303, 307, 308} and upstream.headers.get("location"):
                    next_url = urljoin(current_url, upstream.headers["location"])
                    await upstream.aclose()
                    upstream = None

                    hop_allowed, hop_host_or_err = is_allowed_cdn_url(next_url)
                    if not hop_allowed:
                        await client.aclose()
                        return JsonResponse(
                            {"success": False, "error": f"Blocked redirect target: {hop_host_or_err}"},
                            status=403,
                        )
                    current_url = next_url
                    current_host = hop_host_or_err
                    continue
                break
            else:
                await client.aclose()
                return JsonResponse({"success": False, "error": "Too many upstream redirects."}, status=502)

            if upstream is None or upstream.status_code >= 400:
                code = upstream.status_code if upstream else 502
                if upstream:
                    await upstream.aclose()
                await client.aclose()

                # Automatic HTTP 403 Fallback: re-extract & download via yt-dlp using source_url + format_id
                if code == 403 and source_url:
                    logger.info(
                        "Direct CDN returned HTTP 403 for %s; falling back to yt-dlp with source_url.",
                        current_host,
                    )
                    try:
                        platform = detect_supported_platform(source_url)
                        fallback_sel = None
                        if selector:
                            fallback_sel = (
                                validate_merge_format_spec(selector)
                                if "+" in selector
                                else validate_format_selector(selector)
                            )
                    except DownloaderError as exc:
                        return JsonResponse({"success": False, "error": exc.message}, status=exc.status_code)
                    return await self._stream_ytdlp_file(
                        source_url=source_url,
                        platform=platform,
                        format_selector=fallback_sel,
                        raw_filename=request.query_params.get("filename"),
                        requested_ext=request.query_params.get("ext"),
                        is_audio=is_audio,
                    )

                return JsonResponse(
                    {
                        "success": False,
                        "error": f"Upstream media server returned HTTP {code}. The link may have expired—please extract again.",
                    },
                    status=502 if code >= 500 else code,
                )

        except httpx.RequestError as exc:
            if upstream:
                await upstream.aclose()
            await client.aclose()
            logger.warning("Download proxy request failed for %s: %s", current_host, exc)
            return JsonResponse(
                {"success": False, "error": "Failed to connect to media CDN. Please re-extract the URL."},
                status=502,
            )

        content_type = upstream.headers.get("content-type", "application/octet-stream").split(";")[0].strip()
        content_length = upstream.headers.get("content-length")

        async def stream_chunks():
            try:
                async for chunk in upstream.aiter_bytes(chunk_size=65536):
                    if chunk:
                        yield chunk
            except httpx.StreamError as exc:
                logger.warning("Upstream media stream interrupted: %s", exc)
            finally:
                await upstream.aclose()
                await client.aclose()

        response = StreamingHttpResponse(stream_chunks(), content_type=content_type or "application/octet-stream")
        response["Content-Disposition"] = f'attachment; filename="{download_filename}"'
        response["X-Content-Type-Options"] = "nosniff"
        response["Cache-Control"] = "no-store"
        if content_length and content_length.isdigit():
            response["Content-Length"] = content_length
        return response

    async def _stream_ytdlp_file(
        self,
        source_url: str,
        platform: str,
        format_selector: str | None,
        raw_filename: str | None,
        requested_ext: str | None = None,
        is_audio: bool = False,
    ):
        """
        Download a single format_id or merged format_id+audio_id via yt-dlp
        (preserving session cookies, Referer, and desktop User-Agent) into a temp
        directory and stream it via Django FileResponse with automatic cleanup.
        """
        is_merged = bool(format_selector and "+" in format_selector)
        tmpdir = tempfile.mkdtemp(prefix="zynbox_dl_")
        try:
            if is_merged:
                downloaded_path = await asyncio.wait_for(
                    asyncio.to_thread(merge_media_to_mp4_sync, source_url, platform, format_selector, tmpdir),
                    timeout=120,
                )
            else:
                downloaded_path = await asyncio.wait_for(
                    asyncio.to_thread(
                        download_via_ytdlp_sync,
                        source_url,
                        platform,
                        format_selector,
                        tmpdir,
                        is_audio,
                    ),
                    timeout=120,
                )
        except asyncio.TimeoutError:
            shutil.rmtree(tmpdir, ignore_errors=True)
            return JsonResponse(
                {"success": False, "error": "Download timed out. Please try a lower resolution."},
                status=504,
            )
        except DownloaderError as exc:
            shutil.rmtree(tmpdir, ignore_errors=True)
            return JsonResponse({"success": False, "error": exc.message}, status=exc.status_code)
        except Exception as exc:
            shutil.rmtree(tmpdir, ignore_errors=True)
            logger.exception("Unexpected error during yt-dlp stream download")
            return JsonResponse({"success": False, "error": f"Download failed: {exc}"}, status=502)

        actual_ext = downloaded_path.suffix.lstrip(".").lower() or requested_ext or "mp4"
        final_ext = "mp4" if is_merged else actual_ext
        download_filename = _sanitize_download_filename(raw_filename, final_ext)
        return _build_temp_file_response(downloaded_path, tmpdir, download_filename)

    async def _stream_ffmpeg_merged(
        self,
        video_url: str,
        video_host: str,
        audio_url: str,
        audio_host: str,
        raw_filename: str | None,
    ):
        """Merge separate HD video + audio CDN streams on the fly using ffmpeg pipe:1 (zero disk storage)."""
        ffmpeg_bin = find_ffmpeg_binary()
        if not ffmpeg_bin:
            return JsonResponse({"success": False, "error": "ffmpeg is not available on this server."}, status=503)

        def _format_headers(host: str) -> str:
            hdrs = get_cdn_request_headers(host)
            return "".join(f"{k}: {v}\r\n" for k, v in hdrs.items())

        download_filename = _sanitize_download_filename(raw_filename, "mp4")
        cmd = [
            ffmpeg_bin,
            "-loglevel",
            "error",
            "-y",
            "-headers",
            _format_headers(video_host),
            "-i",
            video_url,
            "-headers",
            _format_headers(audio_host),
            "-i",
            audio_url,
            "-map",
            "0:v:0",
            "-map",
            "1:a:0",
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-shortest",
            "-movflags",
            "frag_keyframe+empty_moov+faststart",
            "-f",
            "mp4",
            "pipe:1",
        ]

        try:
            proc = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
        except OSError as exc:
            logger.error("Failed to start ffmpeg merge process: %s", exc)
            return JsonResponse({"success": False, "error": "Unable to start ffmpeg stream merger."}, status=502)

        async def merged_chunks():
            try:
                assert proc.stdout is not None
                while True:
                    chunk = await proc.stdout.read(65536)
                    if not chunk:
                        break
                    yield chunk
            except Exception as exc:
                logger.warning("ffmpeg merged stream interrupted: %s", exc)
            finally:
                if proc.returncode is None:
                    try:
                        proc.terminate()
                    except ProcessLookupError:
                        pass
                try:
                    await asyncio.wait_for(proc.wait(), timeout=5.0)
                except asyncio.TimeoutError:
                    try:
                        proc.kill()
                        await proc.wait()
                    except ProcessLookupError:
                        pass

        response = StreamingHttpResponse(merged_chunks(), content_type="video/mp4")
        response["Content-Disposition"] = f'attachment; filename="{download_filename}"'
        response["X-Content-Type-Options"] = "nosniff"
        response["Cache-Control"] = "no-store"
        return response


class SupportedPlatformsView(APIView):
    """GET /api/download/platforms/ - List supported platforms and accepted domains."""

    permission_classes = [permissions.AllowAny]

    def get(self, request):
        return Response(
            {
                "platforms": [
                    {"id": platform, "domains": list(domains)}
                    for platform, domains in PLATFORM_DOMAIN_MAP.items()
                ],
                "rate_limits": {
                    "anonymous": settings.REST_FRAMEWORK["DEFAULT_THROTTLE_RATES"]["downloader_anon"],
                    "authenticated": settings.REST_FRAMEWORK["DEFAULT_THROTTLE_RATES"]["downloader_user"],
                },
            }
        )


class DownloadHistoryListView(APIView):
    """GET /api/download/history/ - Return the authenticated user's latest 25 download metadata records."""

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        items = DownloadHistory.objects.filter(user=request.user)[: DownloadHistory.MAX_ENTRIES_PER_USER]
        serializer = DownloadHistorySerializer(items, many=True)
        return Response({"count": len(serializer.data), "results": serializer.data})


class DownloadHistoryDeleteView(APIView):
    """DELETE /api/download/history/<id>/ - Remove a single history record owned by the user."""

    permission_classes = [permissions.IsAuthenticated]

    def delete(self, request, pk: int):
        item = get_object_or_404(DownloadHistory, pk=pk, user=request.user)
        item.delete()
        return Response({"deleted": True}, status=status.HTTP_200_OK)


class DownloadHistoryClearView(APIView):
    """DELETE /api/download/history/clear/ - Clear all download history records for the user."""

    permission_classes = [permissions.IsAuthenticated]

    def delete(self, request):
        deleted_count, _ = DownloadHistory.objects.filter(user=request.user).delete()
        return Response({"deleted": deleted_count}, status=status.HTTP_200_OK)
