"""Unit & API tests for the ZynBox All-in-One Social Media Video & Audio Downloader."""
import os
from pathlib import Path
import tempfile
from unittest.mock import AsyncMock, MagicMock, patch

from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from .cleanup import cleanup_stale_temp_files
from .models import DownloadHistory, SupportedPlatform
from .services import (
    DownloaderError,
    compute_standard_quality,
    detect_supported_platform,
    extract_media_sync,
    find_ffmpeg_binary,
    is_allowed_cdn_url,
    validate_merge_format_spec,
)
from .views import _sanitize_download_filename


class DownloaderTests(APITestCase):
    def setUp(self):
        cache.clear()

    def test_all_seven_platforms_detection_and_ssrf_allowlist(self):
        self.assertEqual(detect_supported_platform("https://www.youtube.com/watch?v=dQw4w9WgXcQ"), "youtube")
        self.assertEqual(detect_supported_platform("https://youtu.be/dQw4w9WgXcQ"), "youtube")
        self.assertEqual(detect_supported_platform("https://vm.tiktok.com/ZM8xxxxxx/"), "tiktok")
        self.assertEqual(detect_supported_platform("https://www.instagram.com/reel/abc123/"), "instagram")
        self.assertEqual(detect_supported_platform("https://fb.watch/xyz123/"), "facebook")
        self.assertEqual(detect_supported_platform("https://x.com/user/status/1234567890"), "twitter")
        self.assertEqual(detect_supported_platform("https://www.pinterest.com/pin/123456/"), "pinterest")
        self.assertEqual(detect_supported_platform("https://www.reddit.com/r/videos/comments/abc/title/"), "reddit")

        with self.assertRaises(DownloaderError):
            detect_supported_platform("http://127.0.0.1/internal-secret")
        with self.assertRaises(DownloaderError):
            detect_supported_platform("https://evil-youtube.com/watch?v=123")

    @patch("apps.downloader.views.extract_media_async", new_callable=AsyncMock)
    def test_info_and_extract_endpoints_return_formats(self, mock_extract):
        mock_extract.return_value = {
            "platform": "tiktok",
            "source_url": "https://www.tiktok.com/@user/video/1234567890",
            "id": "1234567890",
            "title": "Sample TikTok Clip",
            "uploader": "creator",
            "duration_seconds": 15,
            "thumbnail": "https://cdn.tiktok.example/thumb.jpg",
            "watermark_removed": True,
            "best_video_url": "https://v16-webapp.tiktokcdn.com/video-no-wm.mp4",
            "best_audio_url": "https://v16-webapp.tiktokcdn.com/audio.m4a",
            "video_formats": [
                {
                    "format_id": "play_addr_720p",
                    "ext": "mp4",
                    "resolution": "720p",
                    "stream_kind": "combined",
                    "format_label": "720p MP4 (Video + Audio)",
                    "width": 720,
                    "height": 1280,
                    "fps": 30.0,
                    "tbr_kbps": 1200.0,
                    "filesize_bytes": 2400000,
                    "filesize_human": "2.29 MB",
                    "vcodec": "h264",
                    "acodec": "aac",
                    "has_video": True,
                    "has_audio": True,
                    "is_watermarked": False,
                    "protocol": "https",
                    "download_url": "https://v16-webapp.tiktokcdn.com/video-no-wm.mp4",
                }
            ],
            "audio_formats": [
                {
                    "format_id": "audio_m4a",
                    "ext": "m4a",
                    "resolution": "audio",
                    "stream_kind": "audio_only",
                    "format_label": "128kbps M4A (Audio)",
                    "width": None,
                    "height": None,
                    "fps": None,
                    "tbr_kbps": 128.0,
                    "filesize_bytes": 240000,
                    "filesize_human": "234.38 KB",
                    "vcodec": "none",
                    "acodec": "aac",
                    "has_video": False,
                    "has_audio": True,
                    "is_watermarked": False,
                    "protocol": "https",
                    "download_url": "https://v16-webapp.tiktokcdn.com/audio.m4a",
                }
            ],
            "http_headers": {},
        }

        info_url = reverse("downloader-info")
        resp = self.client.post(
            info_url,
            {"url": "https://www.tiktok.com/@user/video/1234567890"},
            format="json",
        )
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertTrue(resp.data["watermark_removed"])
        self.assertEqual(resp.data["video_formats"][0]["resolution"], "720p")
        self.assertEqual(resp.data["audio_formats"][0]["ext"], "m4a")

        # Alias /api/download/extract/ serves from cache seamlessly
        extract_url = reverse("downloader-extract")
        resp2 = self.client.post(
            extract_url,
            {"url": "https://www.tiktok.com/@user/video/1234567890"},
            format="json",
        )
        self.assertEqual(resp2.status_code, status.HTTP_200_OK)
        self.assertTrue(resp2.data["cached"])

    def test_cdn_allowlist_and_filename_sanitization(self):
        for valid_url in (
            "https://rr1---sn-abc.googlevideo.com/videoplayback?id=1",
            "https://v16-webapp.tiktokcdn.com/video.mp4",
            "https://scontent.cdninstagram.com/v/t50.mp4",
            "https://video.xx.fbcdn.net/v/t42.mp4",
            "https://video.twimg.com/ext_tw_video/123/pu/vid/720x1280/clip.mp4",
            "https://v1.pinimg.com/videos/mc/720p/pin.mp4",
            "https://v.redd.it/abc123/DASH_720.mp4",
        ):
            allowed, _ = is_allowed_cdn_url(valid_url)
            self.assertTrue(allowed, f"Expected CDN allowed: {valid_url}")

        bad_local, _ = is_allowed_cdn_url("http://127.0.0.1:8000/admin/")
        bad_spoof, _ = is_allowed_cdn_url("https://evil-googlevideo.com/file.mp4")
        self.assertFalse(bad_local)
        self.assertFalse(bad_spoof)

        self.assertEqual(_sanitize_download_filename("", "mp4"), "ZynBox_video.mp4")
        self.assertEqual(_sanitize_download_filename("My Cool Clip!!", "mp4"), "ZynBox_My_Cool_Clip.mp4")
        self.assertEqual(_sanitize_download_filename("ZynBox_song", "m4a"), "ZynBox_song.m4a")

    def test_stream_proxy_rejects_disallowed_domain(self):
        url = reverse("downloader-stream")
        resp = self.client.get(url, {"url": "http://127.0.0.1/secret.mp4"})
        self.assertEqual(resp.status_code, status.HTTP_403_FORBIDDEN)

    def test_platforms_endpoint_lists_all_seven_platforms(self):
        resp = self.client.get(reverse("downloader-platforms"))
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        platform_ids = {p["id"] for p in resp.data["platforms"]}
        self.assertEqual(
            platform_ids,
            {"youtube", "tiktok", "instagram", "facebook", "twitter", "pinterest", "reddit"},
        )

    def test_standard_quality_labeling_uses_min_width_height(self):
        # Vertical Reels / Shorts / TikToks should use min(width, height)
        self.assertEqual(compute_standard_quality(1080, 1906), ("1080p Full HD", 1080))
        self.assertEqual(compute_standard_quality(720, 1270), ("720p HD", 720))
        self.assertEqual(compute_standard_quality(3840, 2160), ("2160p 4K", 2160))
        self.assertEqual(compute_standard_quality(2560, 1440), ("1440p 2K", 1440))
        self.assertEqual(compute_standard_quality(854, 480), ("480p SD", 480))
        self.assertEqual(compute_standard_quality(640, 360), ("360p", 360))
        self.assertEqual(compute_standard_quality(426, 240), ("240p", 240))
        # Progressive video with missing dimensions must never be labeled "audio"
        label, tier = compute_standard_quality(None, None, format_note="", tbr=800, has_video=True)
        self.assertEqual(label, "SD")
        self.assertEqual(tier, 480)
        self.assertNotIn("audio", label.lower())

    @patch("apps.downloader.services.is_ffmpeg_available", return_value=True)
    @patch("apps.downloader.services.yt_dlp.YoutubeDL")
    def test_deduplication_and_ffmpeg_merge_flagging(self, mock_ydl_cls, _mock_ffmpeg):
        mock_ydl = MagicMock()
        mock_ydl.extract_info.return_value = {
            "id": "reel123",
            "title": "Vertical Reel Test",
            "uploader": "creator",
            "duration": 20,
            "thumbnail": "https://cdn.example/thumb.jpg",
            "formats": [
                # Duplicate 720p combined (one with unknown size, one with known size)
                {
                    "format_id": "22_dup",
                    "ext": "mp4",
                    "width": 720,
                    "height": 1270,
                    "vcodec": "avc1",
                    "acodec": "mp4a",
                    "filesize": None,
                    "url": "https://rr1---sn.googlevideo.com/v720_nosize.mp4",
                },
                {
                    "format_id": "22_good",
                    "ext": "mp4",
                    "width": 720,
                    "height": 1270,
                    "vcodec": "avc1",
                    "acodec": "mp4a",
                    "filesize": 5242880,
                    "url": "https://rr1---sn.googlevideo.com/v720_good.mp4",
                },
                # Silent 720p video-only duplicate (should be dropped since 720p combined exists)
                {
                    "format_id": "136_silent",
                    "ext": "mp4",
                    "width": 720,
                    "height": 1270,
                    "vcodec": "avc1",
                    "acodec": "none",
                    "filesize": 4000000,
                    "url": "https://rr1---sn.googlevideo.com/v720_silent.mp4",
                },
                # 1080p vertical video-only stream (should auto-merge with best audio when ffmpeg is available)
                {
                    "format_id": "137_1080",
                    "ext": "mp4",
                    "width": 1080,
                    "height": 1906,
                    "vcodec": "avc1",
                    "acodec": "none",
                    "filesize": 10485760,
                    "url": "https://rr1---sn.googlevideo.com/v1080.mp4",
                },
                # Progressive stream with missing width/height (must NOT say "audio MP4")
                {
                    "format_id": "prog_sd",
                    "ext": "mp4",
                    "width": None,
                    "height": None,
                    "vcodec": "avc1",
                    "acodec": "mp4a",
                    "tbr": 700,
                    "url": "https://rr1---sn.googlevideo.com/prog_sd.mp4",
                },
                # Audio stream
                {
                    "format_id": "140",
                    "ext": "m4a",
                    "vcodec": "none",
                    "acodec": "mp4a",
                    "tbr": 128,
                    "filesize": 512000,
                    "url": "https://rr1---sn.googlevideo.com/audio140.m4a",
                },
            ],
        }
        mock_ydl_cls.return_value.__enter__.return_value = mock_ydl

        data = extract_media_sync("https://www.youtube.com/shorts/reel123", "youtube")
        self.assertTrue(data["ffmpeg_available"])

        # Should deduplicate 720p down to 1 entry (with known filesize) + 1080p merged + SD progressive = 3 entries
        self.assertEqual(len(data["video_formats"]), 3)
        res_labels = [f["resolution"] for f in data["video_formats"]]
        self.assertEqual(res_labels, ["1080p Full HD", "720p HD", "SD"])

        f1080 = data["video_formats"][0]
        self.assertEqual(f1080["source_url"], "https://www.youtube.com/shorts/reel123")
        self.assertTrue(f1080["can_merge_audio"])
        self.assertEqual(f1080["audio_url"], "https://rr1---sn.googlevideo.com/audio140.m4a")
        self.assertEqual(f1080["audio_format_id"], "140")
        self.assertEqual(f1080["merge_format_spec"], "137_1080+140")
        self.assertEqual(f1080["format_label"], "1080p Full HD MP4 (Video + Audio)")

        f720 = data["video_formats"][1]
        self.assertEqual(f720["format_id"], "22_good")
        self.assertEqual(f720["format_label"], "720p HD MP4 (Video + Audio)")

        fsd = data["video_formats"][2]
        self.assertEqual(fsd["format_label"], "SD MP4 (Video + Audio)")
        # Zero "video_only" entries may exist when ffmpeg is installed
        self.assertTrue(all(f["stream_kind"] != "video_only" for f in data["video_formats"]))

    @patch("apps.downloader.services.shutil.which", return_value=None)
    def test_find_ffmpeg_binary_winget_fallback(self, _mock_which):
        with tempfile.TemporaryDirectory() as tmpdir:
            winget_bin = (
                Path(tmpdir)
                / "Microsoft"
                / "WinGet"
                / "Packages"
                / "Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe"
                / "ffmpeg-7.1-full_build"
                / "bin"
            )
            winget_bin.mkdir(parents=True, exist_ok=True)
            fake_exe = winget_bin / "ffmpeg.exe"
            fake_exe.write_bytes(b"fake")

            with patch.dict(os.environ, {"LOCALAPPDATA": tmpdir, "USERPROFILE": tmpdir}):
                found = find_ffmpeg_binary()
                self.assertEqual(found, str(fake_exe))

    @patch("apps.downloader.views.merge_media_to_mp4_sync")
    @patch("apps.downloader.views.is_ffmpeg_available", return_value=True)
    def test_prepare_and_token_stream_end_to_end_and_cleanup(self, _mock_ffmpeg, mock_merge):
        def fake_merge(source_url, platform, format_spec, out_dir):
            out_file = Path(out_dir) / "merged.mp4"
            out_file.write_bytes(b"FAKE_MERGED_MP4_BYTES")
            return out_file

        mock_merge.side_effect = fake_merge

        prep_resp = self.client.post(
            reverse("downloader-prepare"),
            {
                "source_url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
                "format_spec": "137+140",
                "filename": "ZynBox_Demo_1080p",
            },
            format="json",
        )
        self.assertEqual(prep_resp.status_code, status.HTTP_200_OK)
        data = prep_resp.json()
        self.assertTrue(data["ready"])
        self.assertEqual(data["filename"], "ZynBox_Demo_1080p.mp4")
        token = data["token"]
        self.assertEqual(len(token), 32)

        # Streaming via ?token= immediately returns the merged MP4 attachment and cleans up
        stream_resp = self.client.get(data["download_url"])
        self.assertEqual(stream_resp.status_code, status.HTTP_200_OK)
        self.assertIn('attachment; filename="ZynBox_Demo_1080p.mp4"', stream_resp["Content-Disposition"])
        body = b"".join(stream_resp.streaming_content)
        self.assertEqual(body, b"FAKE_MERGED_MP4_BYTES")

        # Token is single-use and expired once consumed
        retry_resp = self.client.get(data["download_url"])
        self.assertEqual(retry_resp.status_code, status.HTTP_410_GONE)

    def test_download_history_25_entry_cap_and_crud_endpoints(self):
        User = get_user_model()
        user = User.objects.create_user(
            email="history@zynbox.app",
            username="histuser",
            password="StrongPassword123!",
        )

        # Anonymous access to history API is rejected
        anon_resp = self.client.get(reverse("downloader-history-list"))
        self.assertIn(anon_resp.status_code, (status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN))

        # Record 30 items -> automatically pruned to latest 25
        for i in range(1, 31):
            DownloadHistory.record_for_user(
                user,
                url=f"https://www.youtube.com/watch?v=vid{i:03d}",
                title=f"Video #{i}",
                thumbnail_url=f"https://i.ytimg.com/vi/vid{i:03d}/hqdefault.jpg",
                platform=SupportedPlatform.YOUTUBE,
            )

        self.assertEqual(DownloadHistory.objects.filter(user=user).count(), 25)
        self.assertFalse(DownloadHistory.objects.filter(user=user, title="Video #1").exists())
        self.assertTrue(DownloadHistory.objects.filter(user=user, title="Video #30").exists())

        self.client.force_authenticate(user=user)
        list_resp = self.client.get(reverse("downloader-history-list"))
        self.assertEqual(list_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(list_resp.data["count"], 25)
        self.assertEqual(list_resp.data["results"][0]["title"], "Video #30")

        # Delete single entry
        first_id = list_resp.data["results"][0]["id"]
        del_resp = self.client.delete(reverse("downloader-history-delete", kwargs={"pk": first_id}))
        self.assertEqual(del_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(DownloadHistory.objects.filter(user=user).count(), 24)

        # Clear remaining history
        clear_resp = self.client.delete(reverse("downloader-history-clear"))
        self.assertEqual(clear_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(clear_resp.data["deleted"], 24)
        self.assertEqual(DownloadHistory.objects.filter(user=user).count(), 0)

    @patch("apps.downloader.views.download_via_ytdlp_sync")
    def test_tiktok_prepare_and_direct_stream_via_source_url_and_format_id(self, mock_dl):
        created_dirs = []

        def fake_dl(source_url, platform, format_selector, out_dir, prefer_audio_only=False):
            created_dirs.append(Path(out_dir))
            out_file = Path(out_dir) / "media.mp4"
            out_file.write_bytes(b"TIKTOK_MP4_DATA")
            return out_file

        mock_dl.side_effect = fake_dl

        # 1. /api/download/prepare/ with single TikTok format_id (no merge needed)
        prep_resp = self.client.post(
            reverse("downloader-prepare"),
            {
                "source_url": "https://www.tiktok.com/@creator/video/7123456789",
                "format_id": "play_addr_720p",
                "filename": "ZynBox_TikTok_Clip",
            },
            format="json",
        )
        self.assertEqual(prep_resp.status_code, status.HTTP_200_OK)
        prep_data = prep_resp.json()
        self.assertTrue(prep_data["ready"])

        # Serve via FileResponse and verify temp dir is cleaned up on close
        token_resp = self.client.get(prep_data["download_url"])
        self.assertEqual(token_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(b"".join(token_resp.streaming_content), b"TIKTOK_MP4_DATA")
        token_resp.close()
        self.assertFalse(created_dirs[0].exists())

        # 2. Direct /api/download/stream/?source_url=...&format_id=...
        direct_resp = self.client.get(
            reverse("downloader-stream"),
            {
                "source_url": "https://www.tiktok.com/@creator/video/7123456789",
                "format_id": "play_addr_720p",
                "filename": "ZynBox_TikTok_Direct",
            },
        )
        self.assertEqual(direct_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(b"".join(direct_resp.streaming_content), b"TIKTOK_MP4_DATA")
        direct_resp.close()
        self.assertFalse(created_dirs[1].exists())

    @patch("apps.downloader.views.download_via_ytdlp_sync")
    @patch("apps.downloader.views.httpx.AsyncClient")
    def test_direct_cdn_403_automatically_falls_back_to_ytdlp(self, mock_async_client_cls, mock_dl):
        # Simulate TikTok CDN returning HTTP 403 to stateless httpx proxy
        upstream_403 = MagicMock(status_code=403, headers={})
        upstream_403.aclose = AsyncMock()
        mock_client = MagicMock()
        mock_client.build_request.return_value = MagicMock()
        mock_client.send = AsyncMock(return_value=upstream_403)
        mock_client.aclose = AsyncMock()
        mock_async_client_cls.return_value = mock_client

        def fake_dl(source_url, platform, format_selector, out_dir, prefer_audio_only=False):
            out_file = Path(out_dir) / "media.mp4"
            out_file.write_bytes(b"RECOVERED_FROM_403_BY_YTDLP")
            return out_file

        mock_dl.side_effect = fake_dl

        resp = self.client.get(
            reverse("downloader-stream"),
            {
                "url": "https://v16-webapp.tiktokcdn.com/expired-or-blocked.mp4",
                "source_url": "https://www.tiktok.com/@creator/video/7123456789",
                "format_id": "play_addr_720p",
                "direct": "1",
                "filename": "ZynBox_TikTok_Recovered",
            },
        )
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(b"".join(resp.streaming_content), b"RECOVERED_FROM_403_BY_YTDLP")
        resp.close()
        mock_dl.assert_called_once()

    @patch("apps.downloader.views.is_ffmpeg_available", return_value=True)
    def test_stream_proxy_blocks_disallowed_audio_url_during_merge(self, _mock_ffmpeg):
        url = reverse("downloader-stream")
        resp = self.client.get(
            url,
            {
                "url": "https://rr1---sn-abc.googlevideo.com/video.mp4",
                "audio_url": "http://127.0.0.1:8000/internal.m4a",
            },
        )
        self.assertEqual(resp.status_code, status.HTTP_403_FORBIDDEN)

    def test_validate_merge_format_spec(self):
        self.assertEqual(validate_merge_format_spec("137+140"), "137+140")
        self.assertEqual(validate_merge_format_spec("best_1080.mp4+audio-140"), "best_1080.mp4+audio-140")
        with self.assertRaises(DownloaderError):
            validate_merge_format_spec("137;whoami")
        with self.assertRaises(DownloaderError):
            validate_merge_format_spec("137")

    def test_stale_temp_cleanup_removes_only_files_older_than_15_minutes(self):
        with tempfile.TemporaryDirectory() as root_str:
            root = Path(root_str)
            old_prep = root / "zynbox_prep_old123"
            old_dl = root / "zynbox_dl_old456"
            fresh_prep = root / "zynbox_prep_fresh789"
            unrelated = root / "other_app_temp"
            for d in (old_prep, old_dl, fresh_prep, unrelated):
                d.mkdir()
                (d / "clip.mp4").write_bytes(b"data")

            old_ts = os.path.getmtime(old_prep) - 1000  # > 15 minutes ago
            os.utime(old_prep, (old_ts, old_ts))
            os.utime(old_dl, (old_ts, old_ts))
            os.utime(unrelated, (old_ts, old_ts))

            removed = cleanup_stale_temp_files(max_age_seconds=900, tmp_root=root)
            self.assertEqual(removed, 2)
            self.assertFalse(old_prep.exists())
            self.assertFalse(old_dl.exists())
            self.assertTrue(fresh_prep.exists())
            self.assertTrue(unrelated.exists())

    @patch("apps.downloader.views.extract_media_async", new_callable=AsyncMock)
    def test_ip_rate_limit_enforces_15_requests_per_minute(self, mock_extract):
        mock_extract.return_value = {
            "platform": "youtube",
            "source_url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
            "id": "dQw4w9WgXcQ",
            "title": "Rate Limit Test",
            "uploader": "tester",
            "duration_seconds": 10,
            "thumbnail": "",
            "watermark_removed": False,
            "best_video_url": "",
            "best_audio_url": "",
            "video_formats": [],
            "audio_formats": [],
            "http_headers": {},
        }
        info_url = reverse("downloader-info")
        for i in range(15):
            r = self.client.post(
                info_url,
                {"url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ"},
                format="json",
                REMOTE_ADDR="203.0.113.55",
            )
            self.assertEqual(r.status_code, status.HTTP_200_OK, f"Expected 200 on request #{i + 1}")

        blocked = self.client.post(
            info_url,
            {"url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ"},
            format="json",
            REMOTE_ADDR="203.0.113.55",
        )
        self.assertEqual(blocked.status_code, status.HTTP_429_TOO_MANY_REQUESTS)
