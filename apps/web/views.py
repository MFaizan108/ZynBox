"""Views for ZynBox Download History, SEO Guides, Supported Platforms, and Legal pages."""
from django.shortcuts import render

from apps.downloader.seo import HOME_SEO, PLATFORM_SEO_PAGES, build_jsonld_schema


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
