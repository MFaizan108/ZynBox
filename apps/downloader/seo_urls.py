"""SEO Landing Page URL routes for all 10 ZynBox platform & long-tail downloaders."""
from django.urls import path

from .views import platform_downloader_view

seo_urlpatterns = [
    # 5 Core Platform SEO Landing Pages
    path(
        "tiktok-video-downloader/",
        platform_downloader_view,
        {"platform_key": "tiktok"},
        name="seo-tiktok-downloader",
    ),
    path(
        "instagram-reels-downloader/",
        platform_downloader_view,
        {"platform_key": "instagram"},
        name="seo-instagram-downloader",
    ),
    path(
        "youtube-video-downloader/",
        platform_downloader_view,
        {"platform_key": "youtube"},
        name="seo-youtube-downloader",
    ),
    path(
        "facebook-video-downloader/",
        platform_downloader_view,
        {"platform_key": "facebook"},
        name="seo-facebook-downloader",
    ),
    path(
        "twitter-video-downloader/",
        platform_downloader_view,
        {"platform_key": "twitter"},
        name="seo-twitter-downloader",
    ),
    # 5 High-Converting Long-Tail SEO Landing Pages
    path(
        "youtube-to-mp3-converter/",
        platform_downloader_view,
        {"platform_key": "youtube-mp3"},
        name="seo-youtube-mp3-converter",
    ),
    path(
        "youtube-shorts-downloader/",
        platform_downloader_view,
        {"platform_key": "youtube-shorts"},
        name="seo-youtube-shorts-downloader",
    ),
    path(
        "instagram-story-saver/",
        platform_downloader_view,
        {"platform_key": "instagram-story"},
        name="seo-instagram-story-saver",
    ),
    path(
        "pinterest-video-downloader/",
        platform_downloader_view,
        {"platform_key": "pinterest"},
        name="seo-pinterest-video-downloader",
    ),
    path(
        "reddit-video-downloader/",
        platform_downloader_view,
        {"platform_key": "reddit"},
        name="seo-reddit-video-downloader",
    ),
]
