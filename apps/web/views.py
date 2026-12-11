"""Views for ZynBox Download History, App Download, WhatsApp Status Funnel, SEO Guides, and Legal pages."""
import re

from django.db.models import F
from django.http import FileResponse, JsonResponse
from django.shortcuts import render
from django.views.decorators.http import require_http_methods

from apps.downloader.seo import HOME_SEO, PLATFORM_SEO_PAGES, build_jsonld_schema
from .models import AppRelease

PUBLIC_APK_DOWNLOAD_URL = "https://zynbox.duckdns.org/download-app/"


def _parse_version_code(version: str) -> int:
    """Derive an integer Android versionCode from a semantic version string.

    Supports explicit '+<build>' suffixes (e.g. '1.0.3+4' -> 4) and maps
    semantic versions monotonically ('1.0.0' -> 1, '1.0.3' -> 4, '1.0.4' -> 5).
    """
    raw = (version or "").strip().lstrip("vV")
    if not raw:
        return 0
    if "+" in raw:
        version_part, build_part = raw.split("+", 1)
        digits = "".join(ch for ch in build_part if ch.isdigit())
        if digits:
            return int(digits)
        raw = version_part
    parts = [int(p) for p in re.findall(r"\d+", raw)[:3]]
    if not parts:
        return 0
    major = parts[0]
    minor = parts[1] if len(parts) > 1 else 0
    patch = parts[2] if len(parts) > 2 else 0
    if major >= 1:
        return (major - 1) * 10000 + minor * 100 + patch + 1
    return max(1, minor * 100 + patch + 1)


def _get_active_app_release():
    """Return the latest active AppRelease whose APK file exists on storage, or None."""
    release = AppRelease.objects.filter(is_active=True).order_by("-created_at", "-id").first()
    if not release or not release.apk_file:
        return None
    try:
        if release.apk_file.storage.exists(release.apk_file.name):
            return release
    except Exception:
        return None
    return None


@require_http_methods(["GET", "HEAD"])
def app_version_view(request):
    """Lightweight public JSON endpoint (/api/app-version/) for Android in-app update checks."""
    release = _get_active_app_release()
    if release is None:
        release = AppRelease.objects.filter(is_active=True).order_by("-created_at", "-id").first()

    if release is not None:
        raw_version = (release.version or "").strip()
        latest_version = raw_version.lstrip("vV").split("+", 1)[0].strip()
        payload = {
            "latest_version": latest_version,
            "version_code": _parse_version_code(raw_version),
            "file_size_mb": release.file_size_label,
            "release_notes": release.release_notes or "",
            "download_url": PUBLIC_APK_DOWNLOAD_URL,
            "force_update": False,
        }
    else:
        payload = {
            "latest_version": "",
            "version_code": 0,
            "file_size_mb": "",
            "release_notes": "",
            "download_url": PUBLIC_APK_DOWNLOAD_URL,
            "force_update": False,
        }

    response = JsonResponse(payload, status=200)
    response["Cache-Control"] = "no-store"
    return response


def download_app_view(request):
    """Serve the active ZynBox Android APK directly as an attachment (/download-app/)."""
    release = _get_active_app_release()
    if release is not None:
        if request.method == "GET":
            AppRelease.objects.filter(pk=release.pk).update(
                downloads_count=F("downloads_count") + 1
            )
        file_handle = release.apk_file.open("rb")
        response = FileResponse(
            file_handle,
            as_attachment=True,
            filename=release.download_filename,
            content_type="application/vnd.android.package-archive",
        )
        try:
            response["Content-Length"] = str(release.apk_file.size)
        except Exception:
            pass
        response["X-Content-Type-Options"] = "nosniff"
        response["Cache-Control"] = "no-cache, no-store, must-revalidate"
        response["Pragma"] = "no-cache"
        return response

    response = whatsapp_status_saver_view(request, apk_pending=True)
    response["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response["Pragma"] = "no-cache"
    return response


def whatsapp_status_saver_view(request, apk_pending: bool = False):
    """Dedicated SEO-indexed WhatsApp & WhatsApp Business Status Saver Android app funnel page."""
    active_release = None if apk_pending else _get_active_app_release()
    faqs = [
        {
            "question": "Why do I need the ZynBox Android App to save WhatsApp Statuses?",
            "answer": (
                "WhatsApp and WhatsApp Business store viewed statuses privately inside your phone's local storage, "
                "which web browsers cannot access for security reasons. The official ZynBox Android App uses Android's "
                "Storage Access Framework (SAF) so you can view and save HD photo and video statuses directly to your gallery."
            ),
        },
        {
            "question": "Does ZynBox work with both WhatsApp and WhatsApp Business?",
            "answer": (
                "Yes. ZynBox includes separate one-tap tabs for standard WhatsApp and WhatsApp Business so you can "
                "browse, preview, share, and save statuses from either account seamlessly."
            ),
        },
        {
            "question": "Is ZynBox Status Saver compatible with Android 11, 12, 13, 14, and 15?",
            "answer": (
                "Yes. ZynBox uses Android's official Scoped Storage / Storage Access Framework (SAF) folder picker to "
                "safely read the WhatsApp .Statuses directory without requiring root access."
            ),
        },
        {
            "question": "How do I install the ZynBox Android APK safely?",
            "answer": (
                "Tap the Download App (APK) button on this page to download ZynBox-v1.0.0.apk, open the downloaded file "
                "from your notification shade or Downloads app, allow 'Install unknown apps' for your browser if prompted, "
                "and tap Install."
            ),
        },
        {
            "question": "What other features are included inside the ZynBox Android App?",
            "answer": (
                "In addition to WhatsApp & WhatsApp Business Status Saver, the ZynBox Android App includes our full "
                "Social Media Video & Audio Downloader (TikTok No-Watermark, Instagram Reels, YouTube, Facebook, X/Twitter), "
                "an Ookla-style Internet Speed Test, and an offline Saved Downloads media player."
            ),
        },
    ]
    seo = {
        "title": "WhatsApp & WhatsApp Business Status Saver — Download ZynBox Android App",
        "description": (
            "Download and install our ZynBox Android App for WhatsApp & WhatsApp Business Status Download. "
            "Save HD photo and video statuses directly to your gallery on Android 11–15."
        ),
        "keywords": (
            "whatsapp status saver, whatsapp business status downloader, whatsapp status download app, "
            "save whatsapp video status android apk, zynbox android app"
        ),
        "faqs": faqs,
        "features": [
            "WhatsApp & WhatsApp Business HD photo and video status saver",
            "Full Android 11, 12, 13, 14, and 15 SAF Scoped Storage compatibility",
            "Built-in Social Media Video & Audio Downloader (TikTok, Instagram, YouTube, FB, X)",
            "Built-in Ookla-style Internet Speed Test (Ping, Jitter, Download & Upload Mbps)",
            "Offline Saved Downloads manager and built-in HD video player",
        ],
    }
    breadcrumbs = [("Home", "/"), ("WhatsApp Status Saver", "/whatsapp-status-saver/")]
    return render(
        request,
        "web/whatsapp_status.html",
        {
            "active_nav": "whatsapp_status",
            "page_title": "WhatsApp Status Saver",
            "active_release": active_release,
            "apk_pending": apk_pending,
            "seo": seo,
            "breadcrumbs": breadcrumbs,
            "jsonld_schema": build_jsonld_schema(
                request,
                name=seo["title"],
                description=seo["description"],
                faqs=faqs,
                features=seo["features"],
                breadcrumbs=breadcrumbs,
            ),
        },
    )


def speed_test_view(request):
    """Dedicated SEO-indexed Internet Speed Test page (/speed-test/)."""
    faqs = [
        {
            "question": "How accurate is the ZynBox Internet Speed Test?",
            "answer": (
                "ZynBox runs multi-connection parallel download, upload, ping, and jitter tests directly "
                "from your browser against Cloudflare's global edge network, giving you accurate real-world "
                "fiber, cable, 5G, and Wi-Fi throughput in seconds."
            ),
        },
        {
            "question": "What is a good download and upload speed in Mbps?",
            "answer": (
                "For smooth 4K streaming, video calls, and everyday downloads, 50–100 Mbps download and "
                "10–25 Mbps upload are great for most households. Large families, 4K live streamers, and "
                "cloud backups benefit from 200+ Mbps fiber or 5G connections."
            ),
        },
        {
            "question": "What do Ping and Jitter mean for gaming and video calls?",
            "answer": (
                "Ping measures round-trip latency in milliseconds (ms)—under 30 ms is ideal for online "
                "gaming and crisp Zoom/Meet calls. Jitter measures how much your ping fluctuates; lower "
                "jitter (under 10 ms) prevents lag spikes and robotic audio."
            ),
        },
        {
            "question": "Does ZynBox Speed Test work on mobile phones and Wi-Fi?",
            "answer": (
                "Yes. ZynBox Speed Test runs natively in Chrome, Safari, Firefox, and Edge on iPhone, "
                "Android, Windows, and macOS with no app installation required."
            ),
        },
        {
            "question": "Why is my Wi-Fi speed slower than my ISP plan?",
            "answer": (
                "Distance from your router, walls, 2.4 GHz channel congestion, or background downloads on "
                "other devices can reduce Wi-Fi speeds. Try switching to 5 GHz / Wi-Fi 6 or testing via "
                "Ethernet to compare against your ISP's advertised speed."
            ),
        },
    ]
    seo = {
        "title": "Free Internet Speed Test — Check Download, Upload, Ping & Jitter | ZynBox",
        "description": (
            "Run an instant, accurate Ookla-style Internet Speed Test in your browser. Measure real-time "
            "Download Mbps, Upload Mbps, Ping latency, and Jitter on fiber, Wi-Fi, 4G, and 5G with ZynBox."
        ),
        "keywords": (
            "internet speed test, wifi speed test, broadband speed test, ping test, jitter test, "
            "check download upload speed mbps, 5g speed test, fiber speed test, zynbox speed test"
        ),
        "faqs": faqs,
        "features": [
            "Live Ookla-style semicircular speedometer gauge",
            "Multi-connection parallel Download & Upload Mbps testing",
            "Accurate Ping latency and Jitter stability measurement",
            "Automatic client IP, ISP, and global edge server detection",
            "Works free on desktop, iPhone, and Android browsers",
        ],
    }
    breadcrumbs = [("Home", "/"), ("Internet Speed Test", "/speed-test/")]
    return render(
        request,
        "web/speed_test.html",
        {
            "active_nav": "speed_test",
            "page_title": "Internet Speed Test",
            "seo": seo,
            "breadcrumbs": breadcrumbs,
            "jsonld_schema": build_jsonld_schema(
                request,
                name=seo["title"],
                description=seo["description"],
                faqs=faqs,
                features=seo["features"],
                breadcrumbs=breadcrumbs,
            ),
        },
    )


def history_view(request):
    """Download History page (/history/) visible to all visitors (auth-aware UI)."""
    return render(
        request,
        "web/history.html",
        {
            "active_nav": "history",
            "page_title": "Download History",
            "seo": {
                "title": "Download History — ZynBox",
                "description": "View, manage, and re-download your latest 25 saved video and audio links in your ZynBox Download History.",
                "keywords": "ZynBox download history, saved video links, social video downloader history",
            },
        },
    )


def how_to_use_view(request):
    """Dedicated SEO Guide page (/how-to-use/) explaining how to download videos across devices."""
    faqs = [
        {
            "question": "How do I download videos on iPhone or iPad?",
            "answer": (
                "Open ZynBox in Safari, paste any supported public link, choose your MP4 quality, "
                "and tap Download. The file saves to the iOS Files app under Downloads, where you can tap Share → Save Video."
            ),
        },
        {
            "question": "How do I download videos on Android?",
            "answer": (
                "Copy a public link from TikTok, Instagram, YouTube, Facebook, or X, open ZynBox in Chrome, "
                "paste the link, and tap your desired HD MP4 or audio button. Files save directly to your Downloads folder."
            ),
        },
        {
            "question": "Why does ZynBox merge HD video and audio?",
            "answer": (
                "Platforms like YouTube serve 1080p and 4K video separately from audio. ZynBox automatically "
                "merges both tracks on the fly so your MP4 file always plays with crisp sound."
            ),
        },
    ]
    seo = {
        "title": "How to Use ZynBox — Download Social Media Videos & Audio in 3 Steps",
        "description": (
            "Step-by-step guide to downloading HD MP4 videos and MP3/M4A audio from TikTok (no watermark), "
            "Instagram Reels, YouTube, Facebook, and X (Twitter) on iPhone, Android, and desktop."
        ),
        "keywords": (
            "how to download TikTok without watermark, how to save Instagram Reels, how to download YouTube MP4, "
            "ZynBox video downloader guide, save social media videos iPhone Android"
        ),
        "faqs": faqs,
    }
    breadcrumbs = [("Home", "/"), ("How to Use ZynBox", "/how-to-use/")]
    return render(
        request,
        "web/how_to_use.html",
        {
            "active_nav": "how-to-use",
            "page_title": "How to Use ZynBox",
            "seo": seo,
            "breadcrumbs": breadcrumbs,
            "jsonld_schema": build_jsonld_schema(
                request,
                name=seo["title"],
                description=seo["description"],
                faqs=faqs,
                features=HOME_SEO["features"],
                breadcrumbs=breadcrumbs,
            ),
        },
    )


def platforms_view(request):
    """Dedicated Supported Platforms directory (/platforms/) linking to all 10 SEO landing pages."""
    seo = {
        "title": "Supported Social Media Platforms — ZynBox Video & Audio Downloader",
        "description": (
            "Explore all social networks supported by ZynBox: TikTok (No Watermark), Instagram Reels & Stories, "
            "YouTube 4K/1080p, Shorts & MP3, Facebook HD & Reels, X (Twitter) Videos & GIFs, Pinterest, and Reddit."
        ),
        "keywords": (
            "supported video downloader platforms, TikTok downloader, Instagram Reels downloader, "
            "YouTube downloader, YouTube to MP3, YouTube Shorts downloader, Instagram Story saver, "
            "Facebook video downloader, Twitter X video downloader, Pinterest Reddit downloader"
        ),
        "faqs": HOME_SEO["faqs"],
    }
    breadcrumbs = [("Home", "/"), ("Supported Platforms", "/platforms/")]
    all_pages = list(PLATFORM_SEO_PAGES.values())
    return render(
        request,
        "web/platforms.html",
        {
            "active_nav": "platforms",
            "page_title": "Supported Platforms",
            "seo": seo,
            "breadcrumbs": breadcrumbs,
            "core_platform_pages": [p for p in all_pages if p.get("category") == "core"],
            "longtail_platform_pages": [p for p in all_pages if p.get("category") == "longtail"],
            "platform_pages": all_pages,
            "jsonld_schema": build_jsonld_schema(
                request,
                name=seo["title"],
                description=seo["description"],
                faqs=HOME_SEO["faqs"],
                features=HOME_SEO["features"],
                breadcrumbs=breadcrumbs,
            ),
        },
    )


def privacy_view(request):
    seo = {
        "title": "Privacy Policy — ZynBox",
        "description": "Read ZynBox's Privacy Policy explaining our stateless zero-storage streaming proxy, minimal metadata handling, and user data protection.",
        "keywords": "ZynBox privacy policy, stateless video downloader privacy, zero storage downloader",
    }
    breadcrumbs = [("Home", "/"), ("Privacy Policy", "/privacy/")]
    return render(
        request,
        "web/privacy.html",
        {
            "active_nav": "privacy",
            "page_title": "Privacy Policy",
            "seo": seo,
            "breadcrumbs": breadcrumbs,
            "jsonld_schema": build_jsonld_schema(
                request,
                name=seo["title"],
                description=seo["description"],
                faqs=[],
                breadcrumbs=breadcrumbs,
            ),
        },
    )


def dmca_view(request):
    seo = {
        "title": "DMCA & Copyright Policy — ZynBox",
        "description": "ZynBox DMCA compliance policy and instructions for copyright holders requesting URL or channel extraction blocks.",
        "keywords": "ZynBox DMCA policy, copyright compliance, takedown notice",
    }
    breadcrumbs = [("Home", "/"), ("DMCA & Copyright Policy", "/dmca/")]
    return render(
        request,
        "web/dmca.html",
        {
            "active_nav": "dmca",
            "page_title": "DMCA & Copyright Policy",
            "seo": seo,
            "breadcrumbs": breadcrumbs,
            "jsonld_schema": build_jsonld_schema(
                request,
                name=seo["title"],
                description=seo["description"],
                faqs=[],
                breadcrumbs=breadcrumbs,
            ),
        },
    )


def terms_view(request):
    seo = {
        "title": "Terms of Service — ZynBox",
        "description": "Review ZynBox's Terms of Service covering lawful personal use, fair usage rate limits, and third-party media policies.",
        "keywords": "ZynBox terms of service, fair usage policy, video downloader terms",
    }
    breadcrumbs = [("Home", "/"), ("Terms of Service", "/terms/")]
    return render(
        request,
        "web/terms.html",
        {
            "active_nav": "terms",
            "page_title": "Terms of Service",
            "seo": seo,
            "breadcrumbs": breadcrumbs,
            "jsonld_schema": build_jsonld_schema(
                request,
                name=seo["title"],
                description=seo["description"],
                faqs=[],
                breadcrumbs=breadcrumbs,
            ),
        },
    )
