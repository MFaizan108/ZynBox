"""Centralized SEO metadata, 10 platform/long-tail landing pages, and JSON-LD builders for ZynBox."""
from __future__ import annotations

import json
from typing import Any

from django.templatetags.static import static
from django.utils.safestring import mark_safe


DEFAULT_OG_IMAGE_STATIC_PATH = "img/zynbox-og.svg"


HOME_SEO: dict[str, Any] = {
    "slug": "home",
    "platform_key": None,
    "category": "home",
    "nav_key": "downloader",
    "route_name": "web-downloader",
    "title": "ZynBox — All-in-One Social Media Video & Audio Downloader",
    "description": (
        "Download HD MP4 videos and MP3/M4A audio free from YouTube, TikTok (No Watermark), "
        "Instagram Reels & Stories, Facebook, X/Twitter, Pinterest, and Reddit with ZynBox."
    ),
    "keywords": (
        "video downloader, social media video downloader, TikTok downloader no watermark, "
        "Instagram Reels downloader, YouTube video downloader, YouTube to MP3 converter, "
        "Facebook HD downloader, Twitter X video downloader, Pinterest Reddit video downloader, ZynBox"
    ),
    "badge": "Free · Unlimited · No Watermark · Zero Server Storage",
    "h1_prefix": "Download Videos & Audio from ",
    "h1_highlight": "Any Platform",
    "h1_full": "Download Videos & Audio from Any Platform",
    "hero_subtitle": (
        "Paste any public link from YouTube, TikTok, Instagram, Facebook, X/Twitter, Pinterest, "
        "or Reddit to save crisp 1080p/720p MP4 videos and MP3/M4A audio directly to your device."
    ),
    "input_placeholder": "Paste video URL (YouTube, TikTok, Instagram, Facebook, X, Pinterest, Reddit)...",
    "steps_kicker": "Simple & Fast",
    "steps_heading": "How to Download Videos in 3 Steps",
    "steps_subheading": (
        "No software installation or registration required. Works on desktop, Android, and iOS browsers."
    ),
    "steps": [
        {
            "title": "Copy the Video Link",
            "body": (
                "Open YouTube, TikTok, Instagram, Facebook, X/Twitter, Pinterest, or Reddit and tap "
                "Share → Copy Link on any public video or reel."
            ),
        },
        {
            "title": "Paste & Fetch Formats",
            "body": (
                "Tap Paste from Clipboard above and click Fetch Video. ZynBox extracts all available "
                "HD resolutions and audio tracks in seconds."
            ),
        },
        {
            "title": "Pick Quality & Save",
            "body": (
                "Choose 1080p MP4, 720p MP4, 480p, or MP3/M4A Audio. Your file streams straight "
                "to your device as a direct download."
            ),
        },
    ],
    "faq_heading": "Frequently Asked Questions",
    "faq_subheading": "Everything you need to know about downloading HD videos and audio with ZynBox.",
    "faqs": [
        {
            "question": "Is ZynBox completely free to use?",
            "answer": (
                "Yes. ZynBox is 100% free with no software installation or mandatory signup. "
                "Paste any public link and save HD MP4 videos or MP3/M4A audio straight to your device."
            ),
        },
        {
            "question": "Which social media platforms does ZynBox support?",
            "answer": (
                "ZynBox supports YouTube videos, Shorts, and MP3/M4A audio, TikTok (without watermark), "
                "Instagram Reels, Stories & Highlights, Facebook Watch & Reels, X (Twitter) videos & GIFs, "
                "Pinterest Video & Idea Pins, and Reddit videos with audio."
            ),
        },
        {
            "question": "Can I download TikTok videos without the watermark?",
            "answer": (
                "Yes. ZynBox automatically prioritizes clean, original watermark-free HD MP4 TikTok streams "
                "whenever the source provides them."
            ),
        },
        {
            "question": "Does ZynBox store downloaded videos on its servers?",
            "answer": (
                "No. ZynBox uses a stateless streaming architecture. Video and audio streams are delivered "
                "directly to your browser without permanent server-side storage."
            ),
        },
        {
            "question": "Does ZynBox work on iPhone, Android, Windows, and macOS?",
            "answer": (
                "Yes. ZynBox runs entirely in modern web browsers including Safari on iOS, Chrome on Android, "
                "and Chrome, Edge, or Firefox on Windows, macOS, and Linux."
            ),
        },
    ],
    "features": [
        "1080p Full HD, 720p HD, and 4K MP4 video downloads",
        "Watermark-free TikTok video extraction",
        "MP3 and M4A audio-only extraction",
        "Supports YouTube, TikTok, Instagram, Facebook, X/Twitter, Pinterest, and Reddit",
        "Zero server storage with direct browser streaming",
    ],
}


PLATFORM_SEO_PAGES: dict[str, dict[str, Any]] = {
    "tiktok": {
        "slug": "tiktok-video-downloader",
        "platform_key": "tiktok",
        "category": "core",
        "platform_name": "TikTok",
        "short_label": "TikTok Video Downloader",
        "nav_key": "downloader",
        "route_name": "seo-tiktok-downloader",
        "accent_badge": "bg-cyan-500/15 border-cyan-500/35 text-cyan-300",
        "accent_text": "text-cyan-300",
        "accent_border": "border-cyan-500/60 ring-1 ring-cyan-500/30",
        "accent_hover": "hover:border-cyan-500/40",
        "title": "TikTok Video Downloader Without Watermark HD — Free MP4 & MP3 | ZynBox",
        "description": (
            "Download TikTok videos without watermark in crisp 1080p/720p HD MP4 or MP3/M4A audio for free. "
            "Fast, unlimited online TikTok downloader for iPhone, Android, and PC."
        ),
        "keywords": (
            "TikTok video downloader, TikTok downloader without watermark, download TikTok HD MP4, "
            "save TikTok videos no watermark, TikTok to MP3, free TikTok downloader"
        ),
        "badge": "TikTok No-Watermark · Full HD MP4 · Original Sound MP3/M4A",
        "h1_prefix": "TikTok Video Downloader ",
        "h1_highlight": "Without Watermark HD",
        "h1_full": "TikTok Video Downloader Without Watermark HD",
        "hero_subtitle": (
            "Save public TikTok videos cleanly without the TikTok logo or creator watermark in crisp HD MP4, "
            "or extract trending TikTok sounds as MP3/M4A audio in one click."
        ),
        "input_placeholder": "Paste TikTok video URL (https://www.tiktok.com/@creator/video/... or https://vm.tiktok.com/...)...",
        "steps_kicker": "TikTok No-Watermark Guide",
        "steps_heading": "How to Download TikTok Videos Without Watermark",
        "steps_subheading": (
            "Save crisp watermark-free TikTok clips on iOS, Android, Windows, or macOS in seconds."
        ),
        "steps": [
            {
                "title": "Copy the TikTok Share Link",
                "body": (
                    "Open the TikTok app or website, locate the public video you want to save, tap the Share arrow, "
                    "and select Copy Link."
                ),
            },
            {
                "title": "Paste & Enable No-Watermark Mode",
                "body": (
                    "Paste the TikTok URL into ZynBox above and keep watermark removal checked. Click Fetch Video "
                    "to extract clean HD streams automatically."
                ),
            },
            {
                "title": "Download HD MP4 or TikTok Sound",
                "body": (
                    "Choose 1080p/720p MP4 (Video + Audio) for a crystal-clear watermark-free clip, or pick Audio Only "
                    "to save the original soundtrack."
                ),
            },
        ],
        "faq_heading": "TikTok Video Downloader — Frequently Asked Questions",
        "faq_subheading": "Quick answers about removing TikTok watermarks and saving HD clips with ZynBox.",
        "faqs": [
            {
                "question": "How do I download TikTok videos without a watermark?",
                "answer": (
                    "Copy the public TikTok video link using Share → Copy Link, paste it into the ZynBox TikTok "
                    "Downloader above, click Fetch Video, and choose your preferred HD MP4 resolution."
                ),
            },
            {
                "question": "Can I download TikTok videos on iPhone and Android without an app?",
                "answer": (
                    "Yes. ZynBox works directly inside Safari on iPhone/iPad and Chrome on Android—no app store "
                    "download or TikTok login is required."
                ),
            },
            {
                "question": "Can I save TikTok audio or trending sounds as MP3/M4A?",
                "answer": (
                    "Yes. After fetching any TikTok link, click the Audio Only pill or select an audio stream from "
                    "the formats table to save the soundtrack directly to your device."
                ),
            },
            {
                "question": "What resolution are watermark-free TikTok downloads saved in?",
                "answer": (
                    "ZynBox extracts the highest available source quality from TikTok, including 1080p Full HD and "
                    "720p HD MP4 with synchronized audio."
                ),
            },
            {
                "question": "Why can't I download a private TikTok video?",
                "answer": (
                    "ZynBox respects creator privacy and only extracts publicly accessible TikTok videos. Private or "
                    "friends-only accounts cannot be fetched."
                ),
            },
        ],
        "features": [
            "Automatic TikTok watermark removal",
            "1080p Full HD and 720p MP4 downloads",
            "TikTok sound and music audio extraction",
            "Supports tiktok.com, vm.tiktok.com, and vt.tiktok.com links",
        ],
    },
    "instagram": {
        "slug": "instagram-reels-downloader",
        "platform_key": "instagram",
        "category": "core",
        "platform_name": "Instagram Reels",
        "short_label": "Instagram Reels Downloader",
        "nav_key": "downloader",
        "route_name": "seo-instagram-downloader",
        "accent_badge": "bg-pink-500/15 border-pink-500/35 text-pink-300",
        "accent_text": "text-pink-300",
        "accent_border": "border-pink-500/60 ring-1 ring-pink-500/30",
        "accent_hover": "hover:border-pink-500/40",
        "title": "Instagram Reels, Video & Story Downloader — Free HD MP4 | ZynBox",
        "description": (
            "Download public Instagram Reels, Stories, IGTV, and video posts in Full HD MP4 and clear audio "
            "for free. Fast online Instagram Reels downloader with no login required."
        ),
        "keywords": (
            "Instagram Reels downloader, Instagram video downloader, Instagram Story downloader, "
            "download IG Reels HD MP4, save Instagram videos free, ZynBox Instagram saver"
        ),
        "badge": "Instagram Reels · Video Posts · Public Stories · Original HD",
        "h1_prefix": "Instagram Reels, ",
        "h1_highlight": "Video & Story Downloader",
        "h1_full": "Instagram Reels, Video & Story Downloader",
        "hero_subtitle": (
            "Save public Instagram Reels, video posts, and Stories directly to your gallery in original Full HD "
            "MP4 quality with crisp sound—no Instagram login or app install needed."
        ),
        "input_placeholder": "Paste Instagram Reel, Post, or Story URL (https://www.instagram.com/reel/...)...",
        "steps_kicker": "Instagram Saver Guide",
        "steps_heading": "How to Download Instagram Reels & Videos",
        "steps_subheading": (
            "Save public Instagram Reels and video posts in Full HD MP4 on mobile or desktop."
        ),
        "steps": [
            {
                "title": "Copy the Instagram Reel or Video Link",
                "body": (
                    "Open Instagram, tap the Share icon or three-dot menu on any public Reel, Story, or video post, "
                    "and choose Copy Link."
                ),
            },
            {
                "title": "Paste Link & Fetch HD Formats",
                "body": (
                    "Paste the Instagram URL into ZynBox above and press Fetch Video. Our engine locates the original "
                    "MP4 video and audio streams immediately."
                ),
            },
            {
                "title": "Save MP4 or Audio to Your Device",
                "body": (
                    "Select your desired HD MP4 resolution or audio-only track to stream the file directly into "
                    "your device's Downloads folder."
                ),
            },
        ],
        "faq_heading": "Instagram Reels Downloader — Frequently Asked Questions",
        "faq_subheading": "Common questions about downloading Instagram Reels, Stories, and video posts.",
        "faqs": [
            {
                "question": "How do I download Instagram Reels with audio?",
                "answer": (
                    "Copy the public Instagram Reel link, paste it into ZynBox, click Fetch Video, and pick any "
                    "Video + Audio MP4 format. ZynBox ensures sound stays perfectly synchronized."
                ),
            },
            {
                "question": "Do I need to log into my Instagram account to download Reels?",
                "answer": (
                    "No. ZynBox never asks for your Instagram credentials. You can download public Reels and video "
                    "posts anonymously straight from your browser."
                ),
            },
            {
                "question": "Can I download Instagram Stories and video posts too?",
                "answer": (
                    "Yes. Paste the direct link to any publicly accessible Instagram Reel, feed video post, or "
                    "supported Story link to extract downloadable MP4 quality options."
                ),
            },
            {
                "question": "Does ZynBox reduce Instagram video resolution?",
                "answer": (
                    "No. ZynBox fetches the original HD MP4 streams served by Instagram's CDN without re-encoding "
                    "quality loss."
                ),
            },
            {
                "question": "Can I save Instagram Reels on iPhone?",
                "answer": (
                    "Yes. Open ZynBox in Safari on iOS, paste the Reel link, and tap Download. The MP4 file saves "
                    "to your iPhone Files app and can be saved straight to Photos."
                ),
            },
        ],
        "features": [
            "Download public Instagram Reels in Full HD MP4",
            "Save Instagram video posts and supported Stories",
            "Extract Reels audio tracks for offline listening",
            "Zero Instagram login required",
        ],
    },
    "youtube": {
        "slug": "youtube-video-downloader",
        "platform_key": "youtube",
        "category": "core",
        "platform_name": "YouTube",
        "short_label": "YouTube Video Downloader",
        "nav_key": "downloader",
        "route_name": "seo-youtube-downloader",
        "accent_badge": "bg-red-500/15 border-red-500/35 text-red-300",
        "accent_text": "text-red-300",
        "accent_border": "border-red-500/60 ring-1 ring-red-500/30",
        "accent_hover": "hover:border-red-500/40",
        "title": "YouTube Video & MP3 Audio Downloader — 4K, 1080p MP4 | ZynBox",
        "description": (
            "Download YouTube videos, Shorts, and music in 4K, 1080p Full HD, 720p MP4 with audio, or MP3/M4A "
            "audio tracks for free. Fast, reliable YouTube downloader by ZynBox."
        ),
        "keywords": (
            "YouTube video downloader, YouTube to MP3, YouTube MP4 downloader, download YouTube Shorts 1080p, "
            "YouTube 4K downloader, free YouTube audio saver"
        ),
        "badge": "YouTube 4K / 1080p Full HD · YouTube Shorts · MP3 / M4A Audio",
        "h1_prefix": "YouTube Video & ",
        "h1_highlight": "MP3 Audio Downloader",
        "h1_full": "YouTube Video & MP3 Audio Downloader",
        "hero_subtitle": (
            "Convert and download public YouTube videos and Shorts in 4K, 1080p Full HD, 720p MP4 with crisp "
            "merged audio, or save high-bitrate M4A/MP3 audio streams directly to your device."
        ),
        "input_placeholder": "Paste YouTube video or Shorts URL (https://www.youtube.com/watch?v=... or https://youtu.be/...)...",
        "steps_kicker": "YouTube MP4 & Audio Guide",
        "steps_heading": "How to Download YouTube Videos & Audio",
        "steps_subheading": (
            "Save YouTube videos, tutorials, Shorts, and audio tracks in seconds with automatic HD audio merging."
        ),
        "steps": [
            {
                "title": "Copy the YouTube URL",
                "body": (
                    "Open any public YouTube video or YouTube Short, click Share → Copy Link, or copy the address "
                    "directly from your browser bar."
                ),
            },
            {
                "title": "Paste & Inspect Resolutions",
                "body": (
                    "Paste the link into ZynBox and click Fetch Video. We list every available resolution from 4K "
                    "and 1080p Full HD down to 360p plus clean audio-only streams."
                ),
            },
            {
                "title": "Download MP4 Video or Audio",
                "body": (
                    "Click your preferred quality pill (e.g., 1080p Full HD MP4 or Audio Only). ZynBox automatically "
                    "merges HD video + audio so every file plays with full sound."
                ),
            },
        ],
        "faq_heading": "YouTube Video & Audio Downloader — Frequently Asked Questions",
        "faq_subheading": "Answers to top questions about 1080p YouTube downloads, Shorts, and audio extraction.",
        "faqs": [
            {
                "question": "Does ZynBox download 1080p and 4K YouTube videos with sound?",
                "answer": (
                    "Yes. ZynBox automatically merges separate high-definition YouTube video and audio streams via "
                    "FFmpeg so your 1080p, 1440p, and 4K MP4 downloads always include crisp audio."
                ),
            },
            {
                "question": "Can I download YouTube Shorts with ZynBox?",
                "answer": (
                    "Yes. Simply paste any youtube.com/shorts/... link to save vertical YouTube Shorts in full "
                    "1080p or 720p HD MP4 quality."
                ),
            },
            {
                "question": "How do I extract audio only from a YouTube video?",
                "answer": (
                    "Paste the YouTube URL, click Fetch Video, and click the purple Audio Only pill (or pick an "
                    "audio track in the table) to download clean M4A/MP3 audio without video."
                ),
            },
            {
                "question": "Are there limits on how many YouTube videos I can download?",
                "answer": (
                    "Anonymous visitors enjoy generous hourly download allowances, and signing into a free ZynBox "
                    "account unlocks higher rate limits plus Download History."
                ),
            },
            {
                "question": "Does ZynBox support youtu.be short links?",
                "answer": (
                    "Yes. ZynBox supports youtube.com/watch, youtu.be, youtube.com/shorts, and music.youtube.com "
                    "public video links."
                ),
            },
        ],
        "features": [
            "4K, 1440p, 1080p Full HD, and 720p YouTube MP4 downloads",
            "Automatic FFmpeg video + audio merging for zero silent clips",
            "High-bitrate audio-only extraction",
            "Full support for YouTube Shorts and youtu.be links",
        ],
    },
    "facebook": {
        "slug": "facebook-video-downloader",
        "platform_key": "facebook",
        "category": "core",
        "platform_name": "Facebook",
        "short_label": "Facebook Video Downloader",
        "nav_key": "downloader",
        "route_name": "seo-facebook-downloader",
        "accent_badge": "bg-blue-500/15 border-blue-500/35 text-blue-300",
        "accent_text": "text-blue-300",
        "accent_border": "border-blue-500/60 ring-1 ring-blue-500/30",
        "accent_hover": "hover:border-blue-500/40",
        "title": "Facebook HD Video & Reels Downloader — Save FB Watch MP4 Free | ZynBox",
        "description": (
            "Download public Facebook videos, FB Watch clips, and Facebook Reels in 1080p/720p HD MP4 or audio "
            "for free. Works with facebook.com and fb.watch links on any device."
        ),
        "keywords": (
            "Facebook video downloader, Facebook Reels downloader, download FB Watch HD MP4, "
            "save Facebook videos free, fb.watch video downloader, HD Facebook saver"
        ),
        "badge": "Facebook HD 1080p/720p · FB Watch · Facebook Reels",
        "h1_prefix": "Facebook ",
        "h1_highlight": "HD Video & Reels Downloader",
        "h1_full": "Facebook HD Video & Reels Downloader",
        "hero_subtitle": (
            "Download public Facebook Watch videos, feed clips, and Facebook Reels in crisp HD 1080p/720p MP4 "
            "or audio-only format—fast, free, and compatible with facebook.com and fb.watch URLs."
        ),
        "input_placeholder": "Paste Facebook video or Reels URL (https://www.facebook.com/... or https://fb.watch/...)...",
        "steps_kicker": "Facebook HD Download Guide",
        "steps_heading": "How to Download Facebook Videos & Reels in HD",
        "steps_subheading": (
            "Save public Facebook videos and FB Watch clips directly to your phone or computer in 3 easy steps."
        ),
        "steps": [
            {
                "title": "Copy the Facebook Video Link",
                "body": (
                    "On Facebook, tap Share → Copy Link on any public video, FB Watch clip, or Facebook Reel "
                    "(both facebook.com and fb.watch URLs work)."
                ),
            },
            {
                "title": "Paste & Extract HD/SD Streams",
                "body": (
                    "Paste the URL into the box above and press Fetch Video. ZynBox extracts all available HD, SD, "
                    "and audio streams within seconds."
                ),
            },
            {
                "title": "Choose HD MP4 & Save",
                "body": (
                    "Click your preferred 1080p or 720p HD MP4 option to start a direct browser download straight "
                    "to your device."
                ),
            },
        ],
        "faq_heading": "Facebook Video Downloader — Frequently Asked Questions",
        "faq_subheading": "Helpful answers on saving Facebook Watch videos and Facebook Reels in HD.",
        "faqs": [
            {
                "question": "How do I download Facebook videos in 1080p HD?",
                "answer": (
                    "Copy the public Facebook video or fb.watch link, paste it into ZynBox, click Fetch Video, "
                    "and select the 1080p Full HD or 720p HD MP4 download button."
                ),
            },
            {
                "question": "Does ZynBox work with Facebook Reels and fb.watch short links?",
                "answer": (
                    "Yes. ZynBox supports facebook.com/reel, facebook.com/watch, standard feed video URLs, and "
                    "fb.watch shortened links."
                ),
            },
            {
                "question": "Can I download private Facebook group or friends-only videos?",
                "answer": (
                    "No. ZynBox only extracts publicly accessible Facebook videos to protect user privacy and "
                    "avoid requiring your Facebook password."
                ),
            },
            {
                "question": "Where are downloaded Facebook videos saved on my phone?",
                "answer": (
                    "On Android, MP4 files save to your Downloads folder and appear in your Gallery. On iPhone "
                    "Safari, files save to Files → Downloads where you can tap Save Video to move them to Photos."
                ),
            },
            {
                "question": "Is there a watermark added to downloaded Facebook videos?",
                "answer": (
                    "Never. ZynBox delivers the clean original Facebook MP4 video with zero added watermarks."
                ),
            },
        ],
        "features": [
            "1080p Full HD and 720p HD Facebook video downloads",
            "Supports Facebook Reels, FB Watch, and fb.watch links",
            "Audio-only extraction for speeches, clips, and music",
            "No Facebook login or browser extension required",
        ],
    },
    "twitter": {
        "slug": "twitter-video-downloader",
        "platform_key": "twitter",
        "category": "core",
        "platform_name": "X (Twitter)",
        "short_label": "X (Twitter) Downloader",
        "nav_key": "downloader",
        "route_name": "seo-twitter-downloader",
        "accent_badge": "bg-white/10 border-white/25 text-zinc-200",
        "accent_text": "text-zinc-200",
        "accent_border": "border-white/50 ring-1 ring-white/25",
        "accent_hover": "hover:border-white/30",
        "title": "X (Twitter) Video & GIF Downloader — Save HD MP4 Free | ZynBox",
        "description": (
            "Download X (Twitter) videos and animated GIFs in crisp HD MP4 quality with audio for free. "
            "Works with x.com and twitter.com post links on iPhone, Android, and desktop."
        ),
        "keywords": (
            "Twitter video downloader, X video downloader, download Twitter GIF, save X.com videos MP4, "
            "Twitter HD video saver, free X media downloader"
        ),
        "badge": "X.com & Twitter.com · HD MP4 Videos · Twitter GIFs",
        "h1_prefix": "X (Twitter) ",
        "h1_highlight": "Video & GIF Downloader",
        "h1_full": "X (Twitter) Video & GIF Downloader",
        "hero_subtitle": (
            "Extract and save embedded X (Twitter) videos and animated GIFs in full HD MP4 resolution straight "
            "from any public x.com or twitter.com post—no app or bot reply required."
        ),
        "input_placeholder": "Paste X (Twitter) post URL (https://x.com/user/status/... or https://twitter.com/...)...",
        "steps_kicker": "X / Twitter Saver Guide",
        "steps_heading": "How to Download X (Twitter) Videos & GIFs",
        "steps_subheading": (
            "Save any public X/Twitter video or GIF as a crisp MP4 file directly from your browser."
        ),
        "steps": [
            {
                "title": "Copy the X / Twitter Post Link",
                "body": (
                    "Open the post containing the video or GIF on X (Twitter), tap the Share button, and select "
                    "Copy Link."
                ),
            },
            {
                "title": "Paste Link & Fetch Resolutions",
                "body": (
                    "Paste the x.com or twitter.com URL above and click Fetch Video. ZynBox instantly detects all "
                    "available HD and SD MP4 variants."
                ),
            },
            {
                "title": "Save Video or GIF as MP4",
                "body": (
                    "Pick the highest resolution MP4 pill to save the X video or looping GIF cleanly to your "
                    "computer or smartphone."
                ),
            },
        ],
        "faq_heading": "X (Twitter) Video & GIF Downloader — Frequently Asked Questions",
        "faq_subheading": "Everything about saving videos and GIFs from x.com and twitter.com with ZynBox.",
        "faqs": [
            {
                "question": "How do I download a video from X (formerly Twitter)?",
                "answer": (
                    "Tap Share → Copy Link on any public X post, paste the URL into ZynBox above, click Fetch "
                    "Video, and download the HD MP4 stream directly."
                ),
            },
            {
                "question": "Can ZynBox download Twitter GIFs?",
                "answer": (
                    "Yes. X/Twitter stores animated GIFs as lightweight MP4 loops. Paste the post URL into ZynBox "
                    "to save the GIF smoothly in crisp MP4 format."
                ),
            },
            {
                "question": "Does ZynBox support both x.com and twitter.com URLs?",
                "answer": (
                    "Yes. Both modern x.com/user/status/... links and legacy twitter.com links are fully supported."
                ),
            },
            {
                "question": "Can I choose the video resolution for X downloads?",
                "answer": (
                    "Yes. ZynBox lists every bitrate and resolution X provides—such as 1080p, 720p, and 480p—so "
                    "you can pick maximum sharpness or smaller file size."
                ),
            },
            {
                "question": "Do I need to tag a Twitter bot to save videos?",
                "answer": (
                    "No. Simply paste the post link privately into ZynBox without replying publicly or tagging "
                    "third-party bots."
                ),
            },
        ],
        "features": [
            "Download X.com and Twitter.com videos in Full HD MP4",
            "Save Twitter GIFs effortlessly without tagging bots",
            "Multiple resolution options (1080p, 720p, 480p, 360p)",
            "Fast, private browser downloads on iOS, Android, and PC",
        ],
    },
    # --- 5 High-Converting Long-Tail SEO Landing Pages ---
    "youtube-mp3": {
        "slug": "youtube-to-mp3-converter",
        "platform_key": "youtube-mp3",
        "category": "longtail",
        "platform_name": "YouTube Audio",
        "short_label": "YouTube to MP3 Converter",
        "nav_key": "downloader",
        "route_name": "seo-youtube-mp3-converter",
        "accent_badge": "bg-violet-500/15 border-violet-500/35 text-violet-300",
        "accent_text": "text-violet-300",
        "accent_border": "border-violet-500/60 ring-1 ring-violet-500/30",
        "accent_hover": "hover:border-violet-500/40",
        "title": "YouTube to MP3 & M4A Audio Converter — Free High-Bitrate Saver | ZynBox",
        "description": (
            "Convert YouTube videos, podcasts, lectures, and music to crisp MP3 and M4A audio files for free. "
            "Fast online YouTube audio extractor with zero software install on iOS, Android, and desktop."
        ),
        "keywords": (
            "YouTube to MP3 converter, YouTube to M4A audio, extract audio from YouTube, "
            "free YouTube audio downloader, save YouTube podcast MP3, online YT audio converter"
        ),
        "badge": "YouTube to MP3 & M4A · High-Bitrate Audio · Instant Browser Save",
        "h1_prefix": "YouTube to ",
        "h1_highlight": "MP3 & M4A Audio Converter",
        "h1_full": "YouTube to MP3 & M4A Audio Converter",
        "hero_subtitle": (
            "Extract crystal-clear audio tracks from public YouTube videos, podcasts, study lectures, and "
            "acoustic sessions as lightweight M4A or MP3 files directly in your web browser."
        ),
        "input_placeholder": "Paste YouTube video link to extract MP3/M4A audio (https://www.youtube.com/watch?v=...)...",
        "steps_kicker": "YouTube Audio Guide",
        "steps_heading": "How to Convert YouTube Videos to MP3 & M4A Audio",
        "steps_subheading": (
            "Save lightweight, crisp audio files for offline listening on any phone, tablet, or computer."
        ),
        "steps": [
            {
                "title": "Copy Your YouTube Link",
                "body": (
                    "Open any public YouTube video, podcast episode, or lecture on youtube.com or the YouTube app, "
                    "then tap Share → Copy Link."
                ),
            },
            {
                "title": "Paste & Extract Audio Tracks",
                "body": (
                    "Paste the URL into ZynBox above and click Fetch Video. Our extraction engine isolates every "
                    "high-bitrate audio-only stream automatically."
                ),
            },
            {
                "title": "Click Audio Only & Save",
                "body": (
                    "Tap the purple Audio Only pill (or pick your preferred bitrate from the table) to download a "
                    "clean, lightweight audio file ready for offline playback."
                ),
            },
        ],
        "guide": {
            "heading": "Complete Guide to Converting YouTube Videos to MP3 & M4A Audio",
            "sections": [
                {
                    "subheading": "Why Extract Audio Directly Instead of Downloading Full Video?",
                    "body": (
                        "When you want to listen to a long-form interview, language lesson, ambient study mix, "
                        "or public lecture offline, downloading a 1080p video wastes hundreds of megabytes of "
                        "storage and battery life. ZynBox's YouTube to MP3 & M4A Audio Converter isolates only "
                        "the dedicated audio track directly from the media manifest, producing compact files that "
                        "finish downloading in a fraction of the time while preserving clear vocals and stereo separation."
                    ),
                },
                {
                    "subheading": "M4A (AAC) vs. MP3: Choosing the Best Audio Quality",
                    "body": (
                        "YouTube natively encodes its highest-efficiency audio streams using AAC (saved in an M4A "
                        "container) and Opus. Because M4A is delivered straight from the source without lossy "
                        "double-transcoding, a 128kbps M4A stream often sounds cleaner and sharper than a "
                        "re-encoded 192kbps MP3 while occupying less disk space. Modern devices—including iPhone, "
                        "iPad, Android, Windows Media Player, macOS Finder, VLC, and car stereos—play M4A and MP3 "
                        "files natively out of the box."
                    ),
                },
                {
                    "subheading": "Zero-Storage Privacy & Cross-Device Playback Tips",
                    "body": (
                        "Unlike legacy converter websites cluttered with fake download popups or desktop installer "
                        "prompts, ZynBox streams your extracted audio directly from our stateless proxy into your "
                        "browser's Downloads folder without archiving files on server disks. On iOS Safari, open "
                        "the Files app to play your saved audio offline or import it into compatible audio players; "
                        "on Android and desktop, files appear immediately in Downloads. Always ensure you download "
                        "audio strictly for personal, lawful use or from Creative Commons and creator-authorized sources."
                    ),
                },
            ],
        },
        "faq_heading": "YouTube to MP3 & M4A Converter — Frequently Asked Questions",
        "faq_subheading": "Helpful answers about bitrate, M4A compatibility, and offline playback.",
        "faqs": [
            {
                "question": "Can I convert YouTube videos to audio on iPhone and Android?",
                "answer": (
                    "Yes. ZynBox works directly in mobile Safari and Chrome with no app installation. Paste the "
                    "YouTube URL, click Fetch Video, and tap the Audio Only button to save directly to your device."
                ),
            },
            {
                "question": "Why does ZynBox offer M4A alongside MP3 audio?",
                "answer": (
                    "M4A uses YouTube's native AAC audio encoding, delivering superior sound clarity and smaller "
                    "file sizes without lossy re-compression. It plays natively on Apple, Android, Windows, and macOS."
                ),
            },
            {
                "question": "Does ZynBox work with long YouTube podcasts and lectures?",
                "answer": (
                    "Yes. Because ZynBox streams audio-only tracks directly without re-encoding video frames, even "
                    "hour-long podcasts and educational talks extract quickly."
                ),
            },
            {
                "question": "Is there a watermark or intro jingle added to converted audio?",
                "answer": (
                    "Never. ZynBox delivers the unmodified original audio stream straight from the source."
                ),
            },
            {
                "question": "Do I need an account to convert YouTube links to audio?",
                "answer": (
                    "No account is required for everyday conversions. Creating a free ZynBox account is optional "
                    "and unlocks higher hourly rate limits plus synced Download History."
                ),
            },
        ],
        "features": [
            "Direct high-bitrate M4A and MP3 audio extraction",
            "Works with youtube.com, youtu.be, Shorts, and YouTube Music links",
            "Zero desktop software, extensions, or mandatory signup",
            "Fast streaming downloads on iPhone, Android, Windows, and macOS",
        ],
    },
    "youtube-shorts": {
        "slug": "youtube-shorts-downloader",
        "platform_key": "youtube-shorts",
        "category": "longtail",
        "platform_name": "YouTube Shorts",
        "short_label": "YouTube Shorts Downloader",
        "nav_key": "downloader",
        "route_name": "seo-youtube-shorts-downloader",
        "accent_badge": "bg-rose-500/15 border-rose-500/35 text-rose-300",
        "accent_text": "text-rose-300",
        "accent_border": "border-rose-500/60 ring-1 ring-rose-500/30",
        "accent_hover": "hover:border-rose-500/40",
        "title": "YouTube Shorts Video Downloader HD — Free 1080p MP4 Saver | ZynBox",
        "description": (
            "Download YouTube Shorts videos in crisp 1080p Full HD and 720p MP4 with synchronized sound "
            "for free. Clean vertical 9:16 Shorts downloader for mobile and desktop browsers."
        ),
        "keywords": (
            "YouTube Shorts downloader, download YouTube Shorts HD, save YT Shorts 1080p MP4, "
            "YouTube Shorts video saver with audio, free Shorts downloader online"
        ),
        "badge": "YouTube Shorts 1080p Full HD · Vertical 9:16 MP4 · Full Sound",
        "h1_prefix": "YouTube Shorts ",
        "h1_highlight": "Video Downloader HD",
        "h1_full": "YouTube Shorts Video Downloader HD",
        "hero_subtitle": (
            "Save vertical 9:16 YouTube Shorts clips in crystal-clear 1080p Full HD or 720p MP4 with "
            "perfectly synced audio—zero watermark overlays, zero silent files, and zero app installs."
        ),
        "input_placeholder": "Paste YouTube Shorts URL (https://www.youtube.com/shorts/...)...",
        "steps_kicker": "YouTube Shorts Guide",
        "steps_heading": "How to Download YouTube Shorts in 1080p HD",
        "steps_subheading": (
            "Save clean vertical YouTube Shorts videos with audio to your phone or PC in 3 quick steps."
        ),
        "steps": [
            {
                "title": "Copy the YouTube Shorts Link",
                "body": (
                    "Open the YouTube app or website, tap the Share button on any public Short, and choose Copy "
                    "Link to grab the youtube.com/shorts/... URL."
                ),
            },
            {
                "title": "Paste & Detect HD Vertical Streams",
                "body": (
                    "Paste the Shorts URL into ZynBox above and press Fetch Video. ZynBox accurately recognizes "
                    "vertical 1080x1920 and 720x1280 resolutions."
                ),
            },
            {
                "title": "Save 1080p MP4 With Audio",
                "body": (
                    "Select 1080p Full HD MP4 or 720p HD MP4. ZynBox automatically merges video and audio tracks "
                    "so your downloaded Short plays with full sound everywhere."
                ),
            },
        ],
        "guide": {
            "heading": "Why ZynBox Is Built Specifically for Crisp 1080p YouTube Shorts",
            "sections": [
                {
                    "subheading": "True Vertical 1080p Full HD Without Muted Audio",
                    "body": (
                        "Many basic video savers either mislabel vertical 1080x1920 YouTube Shorts or download a "
                        "video-only 1080p stream that plays completely silent on your phone. ZynBox calculates "
                        "standard resolution tiers using the true short edge of vertical frames so 1080x1920 clips "
                        "are properly identified as 1080p Full HD, and our FFmpeg pipeline automatically muxes the "
                        "highest-quality audio track into every HD MP4 download before streaming it to your browser."
                    ),
                },
                {
                    "subheading": "Clean Playback Without On-Screen Clutter",
                    "body": (
                        "Screen-recording a YouTube Short captures subscribe buttons, captions, likes, and "
                        "notification bars while degrading frame smoothness. Downloading the original MP4 stream "
                        "through ZynBox preserves the creator's exact frame rate (including smooth 60fps uploads) "
                        "and crisp vertical aspect ratio without any floating interface icons or compression haze."
                    ),
                },
                {
                    "subheading": "Saving Shorts on iPhone, Android, Windows & macOS",
                    "body": (
                        "Whether you are archiving your own published Shorts for cross-posting or saving a quick "
                        "recipe or workout clip for offline viewing during a flight, ZynBox handles both standard "
                        "youtube.com/shorts/ links and shortened youtu.be share URLs. Everything runs inside your "
                        "existing browser—Safari on iOS saves directly to Files where one tap sends the MP4 to "
                        "Photos, while Android Chrome places clips straight into your Gallery's Downloads album."
                    ),
                },
                {
                    "subheading": "Instant Audio Extraction & Responsible Creator Archiving",
                    "body": (
                        "Need only the narration, sound effect, or royalty-free backing track from a public Short? "
                        "After fetching the URL, click the Audio Only pill to save a lightweight M4A/MP3 stream in "
                        "seconds. Because ZynBox streams directly through a zero-storage proxy, your downloads stay "
                        "fast and private without leaving copies on our servers. Always respect YouTube creators' "
                        "copyrights and download clips strictly for personal, authorized, or fair-use workflows."
                    ),
                },
            ],
        },
        "faq_heading": "YouTube Shorts Downloader — Frequently Asked Questions",
        "faq_subheading": "Everything you need to know about saving HD YouTube Shorts with audio.",
        "faqs": [
            {
                "question": "Why are my 1080p YouTube Shorts downloads sometimes silent on other sites?",
                "answer": (
                    "YouTube stores 1080p video and audio in separate adaptive streams. ZynBox automatically "
                    "merges both tracks via FFmpeg so every 1080p Short you download includes full sound."
                ),
            },
            {
                "question": "Does ZynBox add a watermark to YouTube Shorts downloads?",
                "answer": (
                    "No. ZynBox saves the clean original MP4 video stream with zero added logos or overlays."
                ),
            },
            {
                "question": "Can I download 60fps YouTube Shorts?",
                "answer": (
                    "Yes. If the creator uploaded the Short at 60fps, ZynBox preserves the smooth 60fps stream "
                    "and displays the frame rate in the formats table."
                ),
            },
            {
                "question": "Can I extract just the audio from a YouTube Short?",
                "answer": (
                    "Yes. Click the Audio Only pill after fetching the Short link to save only the soundtrack."
                ),
            },
            {
                "question": "Does ZynBox work on iPhone Safari without installing an app?",
                "answer": (
                    "Yes. Paste any Shorts URL into ZynBox using Safari on iOS and tap Download—the MP4 saves "
                    "straight to your Downloads folder in the Files app."
                ),
            },
        ],
        "features": [
            "True vertical 1080p Full HD and 720p HD YouTube Shorts",
            "Automatic video + audio merging with zero muted clips",
            "Preserves smooth 60fps frame rates when available",
            "Works on iOS Safari, Android Chrome, Windows, and macOS",
        ],
    },
    "instagram-story": {
        "slug": "instagram-story-saver",
        "platform_key": "instagram-story",
        "category": "longtail",
        "platform_name": "Instagram Stories",
        "short_label": "Instagram Story Saver",
        "nav_key": "downloader",
        "route_name": "seo-instagram-story-saver",
        "accent_badge": "bg-fuchsia-500/15 border-fuchsia-500/35 text-fuchsia-300",
        "accent_text": "text-fuchsia-300",
        "accent_border": "border-fuchsia-500/60 ring-1 ring-fuchsia-500/30",
        "accent_hover": "hover:border-fuchsia-500/40",
        "title": "Instagram Story & Highlights Downloader — Free HD Saver | ZynBox",
        "description": (
            "Save public Instagram Stories, Highlights, and Reels in crisp HD MP4 quality anonymously "
            "before they expire. Free online Instagram Story saver with zero login required."
        ),
        "keywords": (
            "Instagram Story saver, Instagram Story downloader, download Instagram Highlights, "
            "save IG Stories HD MP4, anonymous Instagram Story downloader, ZynBox Story saver"
        ),
        "badge": "Instagram Stories · Highlights · Anonymous · Original HD MP4",
        "h1_prefix": "Instagram ",
        "h1_highlight": "Story & Highlights Downloader",
        "h1_full": "Instagram Story & Highlights Downloader",
        "hero_subtitle": (
            "Download public Instagram Stories, Story Highlights, and Reels in original HD MP4 with crisp "
            "audio before they disappear—privately in your browser with no Instagram login."
        ),
        "input_placeholder": "Paste public Instagram Story, Highlight, or Reel link (https://www.instagram.com/stories/...)...",
        "steps_kicker": "Instagram Story Saver Guide",
        "steps_heading": "How to Save Instagram Stories & Highlights in HD",
        "steps_subheading": (
            "Download public Instagram Story videos and Highlights cleanly to your phone or computer."
        ),
        "steps": [
            {
                "title": "Copy the Public Story or Highlight Link",
                "body": (
                    "Open a public Instagram profile, tap the Share icon or three-dot menu on the Story or "
                    "Highlight clip, and select Copy Link."
                ),
            },
            {
                "title": "Paste Link Into ZynBox",
                "body": (
                    "Paste the Instagram URL above and tap Fetch Video. ZynBox retrieves the direct HD MP4 "
                    "video and audio formats automatically."
                ),
            },
            {
                "title": "Download Original HD MP4",
                "body": (
                    "Tap your preferred HD quality pill to download the Story directly to your device without "
                    "logging into Instagram."
                ),
            },
        ],
        "guide": {
            "heading": "How to Save Public Instagram Stories & Highlights Without Losing Quality",
            "sections": [
                {
                    "subheading": "Preserve Ephemeral Public Content Before the 24-Hour Expiry",
                    "body": (
                        "Instagram Stories vanish automatically after 24 hours unless the creator pins them to a "
                        "profile Highlight. Whether you are a social media manager archiving your brand's own "
                        "public announcements, a designer gathering inspiration, or saving a public tutorial clip "
                        "for offline reference, ZynBox lets you grab public Story videos and Highlights in original "
                        "MP4 resolution directly from the browser without screen-recording artifacts."
                    ),
                },
                {
                    "subheading": "No Instagram Password or Third-Party App Login Needed",
                    "body": (
                        "Handing your Instagram username and password to unknown third-party downloader apps puts "
                        "your account at risk of security flags or unauthorized access. ZynBox never asks for your "
                        "Instagram credentials and never requires installing risky browser plugins. Every public "
                        "link is processed statelessly and streamed straight to your device with zero permanent "
                        "media storage on our servers."
                    ),
                },
                {
                    "subheading": "Understanding Public vs. Private Accounts & Audio Sync",
                    "body": (
                        "ZynBox strictly honors Instagram privacy controls and only supports publicly accessible "
                        "Stories, Highlights, Reels, and video posts—private accounts cannot be accessed. For "
                        "supported public video Stories, ZynBox preserves both visual sharpness and original "
                        "soundtracks so downloaded MP4 files play cleanly on iPhone Photos, Android Gallery, "
                        "Windows, and macOS. Always respect creator rights and use saved clips responsibly."
                    ),
                },
                {
                    "subheading": "Tips for Smooth Mobile Saving & Offline Playback",
                    "body": (
                        "Because Instagram Stories are filmed in tall 9:16 vertical HD format, ZynBox automatically "
                        "selects standard H.264/AAC MP4 streams that play natively in Apple Photos, Google Photos, "
                        "VLC, and video editors without codec conversion errors. If you frequently archive your own "
                        "campaigns or inspiration clips, sign in with a free ZynBox account to keep your latest 25 "
                        "links organized in your private Download History for effortless one-click re-fetching."
                    ),
                },
            ],
        },
        "faq_heading": "Instagram Story & Highlights Saver — Frequently Asked Questions",
        "faq_subheading": "Answers about anonymous saving, Highlights support, and mobile downloads.",
        "faqs": [
            {
                "question": "Do I need to sign into Instagram to use ZynBox Story Saver?",
                "answer": (
                    "No. ZynBox never asks for your Instagram login or password. It works directly on public "
                    "Instagram Story, Highlight, and Reel links."
                ),
            },
            {
                "question": "Can I download Instagram Highlights as well as active Stories?",
                "answer": (
                    "Yes. Copy the share link of any publicly accessible Highlight or Story video and paste it "
                    "into ZynBox to extract the HD MP4 stream."
                ),
            },
            {
                "question": "Does ZynBox work on private Instagram accounts?",
                "answer": (
                    "No. To protect user privacy, ZynBox only extracts publicly accessible Instagram media."
                ),
            },
            {
                "question": "Will downloaded Instagram Stories include sound?",
                "answer": (
                    "Yes. Public Instagram Story videos that contain music or voiceover are saved as MP4 files "
                    "with synchronized audio intact."
                ),
            },
            {
                "question": "How do I save a downloaded Story to my iPhone Camera Roll?",
                "answer": (
                    "After downloading in Safari, open the Files app → Downloads, tap the MP4 clip, tap the "
                    "Share icon, and select Save Video."
                ),
            },
        ],
        "features": [
            "Save public Instagram Stories and Highlight clips in HD MP4",
            "Zero Instagram login or account credentials required",
            "Preserves original vertical resolution and synchronized audio",
            "Works seamlessly across iPhone, Android, Windows, and macOS",
        ],
    },
    "pinterest": {
        "slug": "pinterest-video-downloader",
        "platform_key": "pinterest",
        "category": "longtail",
        "platform_name": "Pinterest",
        "short_label": "Pinterest Video Downloader",
        "nav_key": "downloader",
        "route_name": "seo-pinterest-video-downloader",
        "accent_badge": "bg-rose-500/15 border-rose-500/35 text-rose-300",
        "accent_text": "text-rose-300",
        "accent_border": "border-rose-500/60 ring-1 ring-rose-500/30",
        "accent_hover": "hover:border-rose-500/40",
        "title": "Pinterest Video, GIF & Idea Pin Downloader — Free HD MP4 | ZynBox",
        "description": (
            "Download Pinterest videos, animated GIFs, and Idea Pins in crisp 1080p/720p HD MP4 without "
            "watermark. Supports pinterest.com and pin.it links free on mobile and desktop."
        ),
        "keywords": (
            "Pinterest video downloader, download Pinterest GIF, Pinterest Idea Pin downloader, "
            "save Pinterest videos HD MP4, pin.it downloader, free Pinterest video saver"
        ),
        "badge": "Pinterest Video Pins · Animated GIFs · Idea Pins · pin.it Support",
        "h1_prefix": "Pinterest ",
        "h1_highlight": "Video, GIF & Idea Pin Downloader",
        "h1_full": "Pinterest Video, GIF & Idea Pin Downloader",
        "hero_subtitle": (
            "Save public Pinterest Video Pins, DIY tutorials, animated GIFs, and Idea Pins in crisp HD MP4 "
            "directly from pinterest.com or pin.it links—fast, free, and watermark-free."
        ),
        "input_placeholder": "Paste Pinterest Video or Idea Pin link (https://www.pinterest.com/pin/... or https://pin.it/...)...",
        "steps_kicker": "Pinterest Saver Guide",
        "steps_heading": "How to Download Pinterest Videos, GIFs & Idea Pins",
        "steps_subheading": (
            "Save crisp Pinterest Video Pins and DIY guides straight to your gallery in 3 easy steps."
        ),
        "steps": [
            {
                "title": "Copy the Pinterest Pin Link",
                "body": (
                    "Open the Pinterest app or website, open the Video Pin or Idea Pin you want to save, tap "
                    "Share (or the three dots), and choose Copy Link."
                ),
            },
            {
                "title": "Paste Pinterest or pin.it URL",
                "body": (
                    "Paste the pinterest.com/pin/... or pin.it/... short link into ZynBox above and click Fetch "
                    "Video to extract the highest-quality MP4 streams."
                ),
            },
            {
                "title": "Download Crisp HD MP4",
                "body": (
                    "Choose 1080p/720p HD MP4 (or audio-only if available) to download the Pin directly into "
                    "your device's Downloads folder."
                ),
            },
        ],
        "guide": {
            "heading": "Saving Pinterest Video Pins, Animated GIFs & Idea Pins in Full Quality",
            "sections": [
                {
                    "subheading": "Why Pinterest Doesn't Include a Built-In Video Download Button",
                    "body": (
                        "While Pinterest makes it effortless to save static images, Video Pins, recipe walkthroughs, "
                        "home-decor clips, and multi-page Idea Pins do not offer a native Save Video option inside "
                        "the mobile app or desktop browser. ZynBox bridges that gap by resolving both full "
                        "pinterest.com/pin/ addresses and mobile pin.it/ short links directly to their original "
                        "high-definition MP4 video streams."
                    ),
                },
                {
                    "subheading": "Clean MP4 Downloads for Tutorials, Recipes & Animated GIFs",
                    "body": (
                        "Pinterest delivers animated GIFs and short craft videos over adaptive video CDNs. ZynBox "
                        "extracts the sharpest available MP4 variant so you can follow a cooking recipe in the "
                        "kitchen, study an art technique offline, or archive your own published Idea Pins without "
                        "watermark overlays or grainy screen captures."
                    ),
                },
                {
                    "subheading": "Fast, Private Downloads Across iPhone, Android & PC",
                    "body": (
                        "Because ZynBox operates completely in the cloud without requiring browser extensions or "
                        "Pinterest account authentication, you can save public Video Pins cleanly from Safari on "
                        "iPhone, Chrome on Android, or any desktop browser. Our stateless streaming proxy hands the "
                        "MP4 directly to your browser without keeping copies on server disk. Remember to respect "
                        "Pin creators' copyrights and use downloaded media solely for personal, authorized purposes."
                    ),
                },
                {
                    "subheading": "How to Copy Pinterest Links Correctly From Any Device",
                    "body": (
                        "On the Pinterest iOS or Android app, open the Video Pin or Idea Pin full screen, tap the "
                        "Share icon (or three-dot menu), and tap Copy Link—this copies a short pin.it URL that "
                        "ZynBox expands automatically. On desktop Chrome, Safari, or Edge, you can simply copy the "
                        "pinterest.com/pin/... URL from your address bar, paste it above, and download the sharpest "
                        "HD MP4 stream with crisp audio in just one click."
                    ),
                },
            ],
        },
        "faq_heading": "Pinterest Video Downloader — Frequently Asked Questions",
        "faq_subheading": "Quick answers about pin.it links, Idea Pins, GIFs, and HD quality.",
        "faqs": [
            {
                "question": "Does ZynBox support shortened pin.it links from the Pinterest mobile app?",
                "answer": (
                    "Yes. Simply copy the pin.it/... share URL straight from the Pinterest iOS or Android app "
                    "and paste it into ZynBox—it resolves automatically."
                ),
            },
            {
                "question": "Can I download Pinterest Idea Pins and animated GIFs?",
                "answer": (
                    "Yes. ZynBox extracts video streams from public Pinterest Video Pins, Idea Pins, and "
                    "MP4-backed animated GIF Pins in clean HD format."
                ),
            },
            {
                "question": "What format are Pinterest videos saved in?",
                "answer": (
                    "Pinterest videos download as universally compatible MP4 files that play smoothly on iOS, "
                    "Android, Windows, and macOS."
                ),
            },
            {
                "question": "Is there a limit on Pinterest video downloads?",
                "answer": (
                    "ZynBox is free to use with generous hourly allowances, and signing in to a free account "
                    "unlocks higher limits and Download History."
                ),
            },
            {
                "question": "Do I need a Pinterest account to download a public Video Pin?",
                "answer": (
                    "No. As long as you have the public Pin link, ZynBox extracts the video without requiring "
                    "any Pinterest login."
                ),
            },
        ],
        "features": [
            "Download Pinterest Video Pins in crisp 1080p and 720p HD MP4",
            "Full support for pinterest.com and pin.it mobile short links",
            "Save Idea Pins and animated GIFs without watermarks",
            "Zero app installation or Pinterest login required",
        ],
    },
    "reddit": {
        "slug": "reddit-video-downloader",
        "platform_key": "reddit",
        "category": "longtail",
        "platform_name": "Reddit",
        "short_label": "Reddit Video Downloader",
        "nav_key": "downloader",
        "route_name": "seo-reddit-video-downloader",
        "accent_badge": "bg-orange-500/15 border-orange-500/35 text-orange-300",
        "accent_text": "text-orange-300",
        "accent_border": "border-orange-500/60 ring-1 ring-orange-500/30",
        "accent_hover": "hover:border-orange-500/40",
        "title": "Reddit Video Downloader With Audio MP4 — Free HD v.redd.it Saver | ZynBox",
        "description": (
            "Download Reddit videos with audio in crisp 1080p/720p HD MP4 for free. Automatically merges "
            "v.redd.it DASH video and audio tracks so your saved Reddit clips always have sound."
        ),
        "keywords": (
            "Reddit video downloader with audio, download Reddit video MP4, v.redd.it downloader with sound, "
            "save Reddit clips HD, free Reddit video saver online"
        ),
        "badge": "Reddit HD MP4 · Automatic Audio Merge · v.redd.it & redd.it",
        "h1_prefix": "Reddit Video Downloader ",
        "h1_highlight": "With Audio MP4",
        "h1_full": "Reddit Video Downloader With Audio MP4",
        "hero_subtitle": (
            "Save public Reddit videos and v.redd.it clips in full HD MP4 with synchronized sound—ZynBox "
            "automatically merges Reddit's split video and audio streams so you never get silent downloads."
        ),
        "input_placeholder": "Paste Reddit post or v.redd.it link (https://www.reddit.com/r/.../comments/...)...",
        "steps_kicker": "Reddit With-Audio Guide",
        "steps_heading": "How to Download Reddit Videos With Sound",
        "steps_subheading": (
            "Save crisp Reddit MP4 videos with merged audio on iPhone, Android, and desktop in 3 steps."
        ),
        "steps": [
            {
                "title": "Copy the Reddit Post URL",
                "body": (
                    "Open any public Reddit video post on reddit.com or the Reddit mobile app, tap Share, and "
                    "select Copy Link."
                ),
            },
            {
                "title": "Paste & Merge Audio + Video",
                "body": (
                    "Paste the reddit.com or v.redd.it link into ZynBox above and press Fetch Video. ZynBox "
                    "detects both the HD DASH video track and its matching audio stream."
                ),
            },
            {
                "title": "Download Complete MP4 With Sound",
                "body": (
                    "Click your preferred 1080p or 720p Video + Audio MP4 pill. ZynBox muxes the streams cleanly "
                    "so your clip plays with crisp sound in every media player."
                ),
            },
        ],
        "guide": {
            "heading": "Why Most Reddit Video Downloads Have No Sound — And How ZynBox Fixes It",
            "sections": [
                {
                    "subheading": "Understanding Reddit's Split v.redd.it DASH Architecture",
                    "body": (
                        "When you right-click or use a simple scraper to save a clip hosted on v.redd.it, you "
                        "usually end up with a frustratingly silent MP4 file. That happens because Reddit stores "
                        "its DASH video frames and audio tracks in completely separate files on its CDN. ZynBox's "
                        "Reddit Video Downloader automatically inspects the post manifest, pairs the highest-"
                        "resolution video stream (1080p, 720p, or 480p) with its synchronized audio track, and "
                        "merges them cleanly via FFmpeg into one ready-to-play MP4 file."
                    ),
                },
                {
                    "subheading": "Supports reddit.com, old.reddit.com, v.redd.it & Mobile Share Links",
                    "body": (
                        "Reddit uses several link formats across desktop, Old Reddit, and the official iOS/Android "
                        "apps—including standard /r/subreddit/comments/... permalinks, shortened redd.it links, "
                        "mobile /s/ share URLs, and direct v.redd.it addresses. ZynBox recognizes all of these "
                        "automatically without requiring you to summon comment bots or clutter public threads."
                    ),
                },
                {
                    "subheading": "Share-Ready MP4 Files With Zero Watermarks or App Bloat",
                    "body": (
                        "Saved clips download directly to your browser as clean, standard H.264/AAC MP4 files "
                        "without Reddit's end-card watermark or third-party branding—ready to share in group "
                        "chats or watch offline on iPhone, Android, Windows, or macOS. ZynBox never permanently "
                        "archives downloaded media on disk, ensuring fast, private extraction every time."
                    ),
                },
                {
                    "subheading": "Choosing Between 1080p HD, 720p & Audio-Only Extraction",
                    "body": (
                        "After pasting a public Reddit thread link, ZynBox presents every available resolution pill "
                        "along with estimated file sizes so you can grab maximum 1080p clarity for desktop viewing "
                        "or a compact 480p/720p MP4 for messaging apps like WhatsApp, Discord, and Telegram. If "
                        "the post contains commentary or music you want to save separately, click Audio Only to "
                        "extract just the audio track directly."
                    ),
                },
            ],
        },
        "faq_heading": "Reddit Video Downloader — Frequently Asked Questions",
        "faq_subheading": "Everything about downloading v.redd.it clips with sound and HD resolution.",
        "faqs": [
            {
                "question": "Why does ZynBox include audio when downloading Reddit videos?",
                "answer": (
                    "Reddit stores video and audio in separate DASH streams on v.redd.it. ZynBox automatically "
                    "downloads and merges both streams with FFmpeg so your MP4 always includes synchronized sound."
                ),
            },
            {
                "question": "Do I need to comment or tag a Reddit bot to download videos?",
                "answer": (
                    "No. Simply copy the post URL and paste it privately into ZynBox—no public bot replies "
                    "or Reddit login required."
                ),
            },
            {
                "question": "What if a Reddit video originally has no audio (like a GIF)?",
                "answer": (
                    "If the original Reddit upload is a silent clip or GIF, ZynBox still extracts the crisp "
                    "HD MP4 video stream cleanly."
                ),
            },
            {
                "question": "Does ZynBox support mobile Reddit share links?",
                "answer": (
                    "Yes. Both reddit.com/r/.../s/... mobile share links, standard comment links, old.reddit.com, "
                    "and v.redd.it links are supported."
                ),
            },
            {
                "question": "Can I download Reddit videos on iPhone and Android?",
                "answer": (
                    "Yes. Open ZynBox in Safari or Chrome on your phone, paste the Reddit link, and tap your "
                    "desired HD MP4 resolution to save directly to your device."
                ),
            },
        ],
        "features": [
            "Automatic FFmpeg merging of v.redd.it video + audio tracks",
            "1080p Full HD, 720p HD, and 480p MP4 downloads with sound",
            "Supports reddit.com, old.reddit.com, redd.it, and v.redd.it URLs",
            "Zero Reddit bot replies, watermarks, or app installs",
        ],
    },
}


PLATFORM_SEO_NAV_LIST: list[dict[str, str]] = [
    {
        "key": key,
        "category": cfg["category"],
        "name": cfg["platform_name"],
        "short_label": cfg["short_label"],
        "h1_full": cfg["h1_full"],
        "route_name": cfg["route_name"],
        "slug": cfg["slug"],
        "accent_badge": cfg["accent_badge"],
    }
    for key, cfg in PLATFORM_SEO_PAGES.items()
]

CORE_PLATFORM_SEO_LINKS: list[dict[str, str]] = [
    item for item in PLATFORM_SEO_NAV_LIST if item["category"] == "core"
]

LONGTAIL_PLATFORM_SEO_LINKS: list[dict[str, str]] = [
    item for item in PLATFORM_SEO_NAV_LIST if item["category"] == "longtail"
]


def build_absolute_canonical(request) -> str:
    """Return canonical absolute URL strictly stripped of query parameters (UTM/ref/etc.)."""
    return f"{request.scheme}://{request.get_host()}{request.path}"


def build_og_image_url(request) -> str:
    """Return absolute URL to ZynBox's 1200x630 Open Graph preview banner."""
    return f"{request.scheme}://{request.get_host()}{static(DEFAULT_OG_IMAGE_STATIC_PATH)}"


def build_breadcrumbs_schema(request, breadcrumbs: list[tuple[str, str]]) -> dict[str, Any]:
    """Build a valid Schema.org BreadcrumbList node from (name, path_or_url) pairs."""
    origin = f"{request.scheme}://{request.get_host()}"
    elements = []
    for position, (label, target) in enumerate(breadcrumbs, start=1):
        full_url = target if target.startswith(("http://", "https://")) else f"{origin}{target}"
        elements.append(
            {
                "@type": "ListItem",
                "position": position,
                "name": label,
                "item": full_url,
            }
        )
    return {
        "@type": "BreadcrumbList",
        "itemListElement": elements,
    }


def build_jsonld_schema(
    request,
    *,
    name: str,
    description: str,
    faqs: list[dict[str, str]] | None = None,
    features: list[str] | None = None,
    breadcrumbs: list[tuple[str, str]] | None = None,
) -> str:
    """
    Build valid JSON-LD structured data combining WebApplication, FAQPage, and
    BreadcrumbList so Google Search renders rich snippets and clean breadcrumbs.
    """
    canonical_url = build_absolute_canonical(request)
    web_app: dict[str, Any] = {
        "@type": "WebApplication",
        "name": name,
        "url": canonical_url,
        "description": description,
        "applicationCategory": "MultimediaApplication",
        "operatingSystem": "All",
        "browserRequirements": "Requires JavaScript. Compatible with Chrome, Safari, Firefox, and Edge.",
        "offers": {
            "@type": "Offer",
            "price": "0",
            "priceCurrency": "USD",
        },
        "publisher": {
            "@type": "Organization",
            "name": "ZynBox",
            "url": f"{request.scheme}://{request.get_host()}/",
            "logo": {
                "@type": "ImageObject",
                "url": build_og_image_url(request),
            },
        },
    }
    if features:
        web_app["featureList"] = features

    graph: list[dict[str, Any]] = [web_app]

    faq_items = faqs if faqs is not None else HOME_SEO["faqs"]
    if faq_items:
        graph.append(
            {
                "@type": "FAQPage",
                "mainEntity": [
                    {
                        "@type": "Question",
                        "name": item["question"],
                        "acceptedAnswer": {
                            "@type": "Answer",
                            "text": item["answer"],
                        },
                    }
                    for item in faq_items
                ],
            }
        )

    if breadcrumbs:
        graph.append(build_breadcrumbs_schema(request, breadcrumbs))

    payload = {
        "@context": "https://schema.org",
        "@graph": graph,
    }
    raw_json = json.dumps(payload, ensure_ascii=False)
    return mark_safe(raw_json.replace("</", "<\\/"))
