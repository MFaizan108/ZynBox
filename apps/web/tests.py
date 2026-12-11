"""Tests for the ZynBox Downloader landing page, Technical SEO, platform landing pages, legal pages, and seed_zynbox command."""
from io import StringIO
import json
import re
import tempfile
import xml.etree.ElementTree as ET

from django.conf import settings
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.test import TestCase, override_settings
from django.urls import reverse

from apps.ads.models import AdSlot
from apps.web.models import AppRelease


class WebPagesAndSeedTests(TestCase):
    def test_landing_page_is_downloader(self):
        resp = self.client.get("/")
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "/static/img/zynbox-icon.svg")
        self.assertContains(resp, 'href="/history/"')
        self.assertContains(resp, "Paste from Clipboard")
        self.assertContains(resp, "Clear URL")
        self.assertContains(resp, "Fetch Video")
        self.assertContains(resp, "/api/download/info/")
        self.assertContains(resp, "/api/download/prepare/")
        self.assertContains(resp, "/api/download/stream/")
        self.assertContains(resp, "Generating Direct Download Link...")
        self.assertContains(resp, "Merging Video &amp; Audio...")
        self.assertContains(resp, "How to Download Videos in 3 Steps")
        self.assertContains(resp, "Supported Social Media Platforms")
        self.assertNotContains(resp, "No Sound")
        self.assertNotContains(resp, "formatTab")

    def test_history_and_social_auth_pages_render_ok(self):
        hist_resp = self.client.get(reverse("web-history"))
        self.assertEqual(hist_resp.status_code, 200)
        self.assertContains(hist_resp, "Sign in to access your Download History")
        self.assertContains(hist_resp, "Continue with Google")
        self.assertContains(hist_resp, "Download Again")
        self.assertContains(hist_resp, "Clear History")

        for route_name in ("account_login", "account_signup"):
            auth_resp = self.client.get(reverse(route_name))
            self.assertEqual(auth_resp.status_code, 200, f"Failed for {route_name}")
            self.assertContains(auth_resp, "Continue with Google")
            self.assertContains(auth_resp, "Continue with Facebook")

    def test_legal_and_guide_pages_render_ok(self):
        for route_name in ("web-how-to-use", "web-platforms", "web-privacy", "web-dmca", "web-terms"):
            resp = self.client.get(reverse(route_name))
            self.assertEqual(resp.status_code, 200, f"Failed for {route_name}")
            html = resp.content.decode("utf-8")
            self.assertEqual(len(re.findall(r"<h1\b", html)), 1, f"Expected single <h1> on {route_name}")
            self.assertIn("<main", html)
            self.assertIn("<header", html)
            self.assertIn("<nav", html)
            self.assertIn("<article", html)
            self.assertIn("<footer", html)

    def test_seed_zynbox_creates_expected_active_ad_slots(self):
        out = StringIO()
        call_command("seed_zynbox", stdout=out)

        expected_keys = {
            "downloader_interstitial_gate",
            "web_top_banner",
            "downloader_mid_banner",
            "web_bottom_banner",
        }
        active_keys = set(AdSlot.objects.filter(is_active=True).values_list("slot_key", flat=True))
        self.assertTrue(expected_keys.issubset(active_keys))


class TechnicalSEOTests(TestCase):
    CORE_PLATFORM_CASES = [
        ("/tiktok-video-downloader/", "TikTok Video Downloader Without Watermark HD"),
        ("/instagram-reels-downloader/", "Instagram Reels, Video & Story Downloader"),
        ("/youtube-video-downloader/", "YouTube Video & MP3 Audio Downloader"),
        ("/facebook-video-downloader/", "Facebook HD Video & Reels Downloader"),
        ("/twitter-video-downloader/", "X (Twitter) Video & GIF Downloader"),
    ]

    LONGTAIL_PLATFORM_CASES = [
        ("/youtube-to-mp3-converter/", "YouTube to MP3 & M4A Audio Converter"),
        ("/youtube-shorts-downloader/", "YouTube Shorts Video Downloader HD"),
        ("/instagram-story-saver/", "Instagram Story & Highlights Downloader"),
        ("/pinterest-video-downloader/", "Pinterest Video, GIF & Idea Pin Downloader"),
        ("/reddit-video-downloader/", "Reddit Video Downloader With Audio MP4"),
    ]

    ALL_TEN_SEO_CASES = CORE_PLATFORM_CASES + LONGTAIL_PLATFORM_CASES

    def _extract_jsonld_graph(self, html: str, url_path: str) -> list[dict]:
        ld_match = re.search(
            r'<script type="application/ld\+json">(.*?)</script>',
            html,
            flags=re.DOTALL,
        )
        self.assertIsNotNone(ld_match, f"Missing JSON-LD on {url_path}")
        ld_data = json.loads(ld_match.group(1))
        self.assertEqual(ld_data["@context"], "https://schema.org")
        return ld_data["@graph"]

    def test_google_site_verification_endpoint(self):
        resp = self.client.get("/google86d4628478adf123.html")
        self.assertEqual(resp.status_code, 200)
        self.assertTrue(resp["Content-Type"].startswith("text/html"))
        self.assertEqual(
            resp.content.decode("utf-8"),
            "google-site-verification: google86d4628478adf123.html",
        )

    def test_robots_txt_endpoint(self):
        resp = self.client.get("/robots.txt")
        self.assertEqual(resp.status_code, 200)
        self.assertTrue(resp["Content-Type"].startswith("text/plain"))
        body = resp.content.decode("utf-8")
        self.assertIn("User-agent: *", body)
        self.assertIn("Allow: /", body)
        self.assertIn("Disallow: /admin/", body)
        self.assertIn("Disallow: /api/", body)
        self.assertIn("Sitemap: http://testserver/sitemap.xml", body)

    def test_sitemap_xml_lists_all_ten_seo_pages_and_info_urls(self):
        resp = self.client.get("/sitemap.xml")
        self.assertEqual(resp.status_code, 200)
        self.assertIn("xml", resp["Content-Type"])

        root = ET.fromstring(resp.content)
        ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        url_nodes = root.findall("sm:url", ns)
        self.assertGreaterEqual(len(url_nodes), 15)

        loc_priorities = {}
        for node in url_nodes:
            loc = node.findtext("sm:loc", default="", namespaces=ns)
            lastmod = node.findtext("sm:lastmod", default="", namespaces=ns)
            changefreq = node.findtext("sm:changefreq", default="", namespaces=ns)
            priority = node.findtext("sm:priority", default="", namespaces=ns)
            loc_priorities[loc] = priority
            self.assertTrue(lastmod, f"Missing <lastmod> for {loc}")
            self.assertEqual(changefreq, "weekly", f"Unexpected <changefreq> for {loc}")
            self.assertTrue(priority, f"Missing <priority> for {loc}")

        for url_path, _ in self.ALL_TEN_SEO_CASES:
            full_loc = f"http://testserver{url_path}"
            self.assertIn(full_loc, loc_priorities)
            self.assertEqual(loc_priorities[full_loc], "0.9")

        for extra_path in ("/", "/speed-test/", "/whatsapp-status-saver/", "/how-to-use/", "/platforms/", "/dmca/", "/privacy/", "/terms/"):
            self.assertIn(f"http://testserver{extra_path}", loc_priorities)
        self.assertEqual(loc_priorities["http://testserver/speed-test/"], "0.9")
        self.assertEqual(loc_priorities["http://testserver/whatsapp-status-saver/"], "0.9")

    def test_all_ten_platform_and_longtail_seo_pages_and_schemas(self):
        longtail_paths = {p for p, _ in self.LONGTAIL_PLATFORM_CASES}

        for url_path, expected_h1 in self.ALL_TEN_SEO_CASES:
            with self.subTest(url_path=url_path):
                resp = self.client.get(url_path)
                self.assertEqual(resp.status_code, 200)
                html = resp.content.decode("utf-8")

                # Zero render-blocking Tailwind CDN; static minified CSS + deferred scripts
                self.assertNotIn("cdn.tailwindcss.com", html)
                self.assertIn("/static/css/zynbox.min.css", html)
                self.assertIn('<script defer src="/static/js/zynbox-shell.js"></script>', html)
                self.assertIn('<script defer src="https://cdn.jsdelivr.net/npm/alpinejs', html)

                # PWA manifest & OG 1200x630 social preview image
                self.assertIn('<link rel="manifest" href="/static/manifest.json"', html)
                self.assertIn('<meta name="theme-color" content="#0b0b0f"', html)
                self.assertIn('property="og:image" content="http://testserver/static/img/zynbox-og.svg"', html)
                self.assertIn('name="twitter:image" content="http://testserver/static/img/zynbox-og.svg"', html)

                # Single <h1> containing exact high-intent keyword heading
                h1_matches = re.findall(r"<h1\b[^>]*>(.*?)</h1>", html, flags=re.DOTALL)
                self.assertEqual(len(h1_matches), 1)
                h1_text = re.sub(r"<[^>]+>", "", h1_matches[0])
                h1_text = re.sub(r"\s+", " ", h1_text).replace("&amp;", "&").strip()
                self.assertEqual(h1_text, expected_h1)

                # Core meta tags, canonical URL, Open Graph & Twitter Cards
                self.assertIn(f'<link rel="canonical" href="http://testserver{url_path}"', html)
                self.assertIn('<meta name="robots" content="index, follow"', html)
                self.assertIn('<meta name="description"', html)
                self.assertIn('<meta name="keywords"', html)
                self.assertIn('property="og:title"', html)
                self.assertIn('property="og:description"', html)
                self.assertIn(f'property="og:url" content="http://testserver{url_path}"', html)
                self.assertIn('property="og:type" content="website"', html)
                self.assertIn('name="twitter:card" content="summary_large_image"', html)
                self.assertIn('name="twitter:title"', html)
                self.assertIn('name="twitter:description"', html)

                # Preconnect hints & lazy loading for Core Web Vitals
                self.assertIn('rel="preconnect" href="https://fonts.googleapis.com"', html)
                self.assertIn('rel="preconnect" href="https://cdn.jsdelivr.net"', html)
                self.assertIn('loading="lazy"', html)

                # Downloader widget reused
                self.assertIn("/api/download/info/", html)
                self.assertIn("Fetch Video", html)

                # All 10 platform/long-tail URLs linked cleanly in footer & platforms grid
                for sibling_path, _ in self.ALL_TEN_SEO_CASES:
                    self.assertIn(f'href="{sibling_path}"', html)

                # Long-tail pages include 250+ word helpful editorial guide
                if url_path in longtail_paths:
                    guide_match = re.search(r'<section id="guide"[^>]*>(.*?)</section>', html, flags=re.DOTALL)
                    self.assertIsNotNone(guide_match, f"Missing editorial guide on {url_path}")
                    guide_text = re.sub(r"<[^>]+>", " ", guide_match.group(1))
                    word_count = len(re.findall(r"\b[\w'-]+\b", guide_text))
                    self.assertGreaterEqual(word_count, 250, f"Guide too short ({word_count} words) on {url_path}")

                # Valid JSON-LD containing WebApplication, FAQPage, and BreadcrumbList
                graph = self._extract_jsonld_graph(html, url_path)
                graph_types = {entry["@type"] for entry in graph}
                self.assertIn("WebApplication", graph_types)
                self.assertIn("FAQPage", graph_types)
                self.assertIn("BreadcrumbList", graph_types)

                faq_node = next(e for e in graph if e["@type"] == "FAQPage")
                self.assertGreaterEqual(len(faq_node["mainEntity"]), 5)

                bc_node = next(e for e in graph if e["@type"] == "BreadcrumbList")
                self.assertEqual(len(bc_node["itemListElement"]), 3)
                self.assertEqual(bc_node["itemListElement"][0]["item"], "http://testserver/")
                self.assertEqual(bc_node["itemListElement"][2]["item"], f"http://testserver{url_path}")

    def test_canonical_strips_utm_and_ref_query_parameters(self):
        for path in ("/", "/tiktok-video-downloader/", "/youtube-to-mp3-converter/", "/platforms/"):
            resp = self.client.get(f"{path}?utm_source=google&utm_medium=cpc&ref=promo123")
            self.assertEqual(resp.status_code, 200)
            html = resp.content.decode("utf-8")
            expected_canonical = f'<link rel="canonical" href="http://testserver{path}" />'
            self.assertIn(expected_canonical, html)
            self.assertNotIn("utm_source", html)

    def test_crawl_budget_noindex_nofollow_on_history_and_accounts(self):
        for path in ("/history/", "/accounts/login/", "/accounts/signup/", "/accounts/password/reset/"):
            resp = self.client.get(path)
            self.assertEqual(resp.status_code, 200, f"Expected 200 for {path}")
            self.assertEqual(resp.get("X-Robots-Tag"), "noindex, nofollow", f"Missing X-Robots-Tag on {path}")
            html = resp.content.decode("utf-8")
            if path in ("/history/", "/accounts/login/", "/accounts/signup/"):
                self.assertIn('<meta name="robots" content="noindex, nofollow"', html)

    def test_info_pages_include_breadcrumb_list_schema(self):
        for path in ("/how-to-use/", "/platforms/", "/dmca/", "/privacy/", "/terms/"):
            resp = self.client.get(path)
            self.assertEqual(resp.status_code, 200)
            graph = self._extract_jsonld_graph(resp.content.decode("utf-8"), path)
            graph_types = {entry["@type"] for entry in graph}
            self.assertIn("BreadcrumbList", graph_types, f"Missing BreadcrumbList on {path}")

    def test_static_pwa_manifest_og_image_and_minified_css_serve_200(self):
        manifest_resp = self.client.get("/static/manifest.json")
        self.assertEqual(manifest_resp.status_code, 200)
        manifest_body = b"".join(manifest_resp.streaming_content) if manifest_resp.streaming else manifest_resp.content
        manifest_data = json.loads(manifest_body.decode("utf-8"))
        self.assertEqual(manifest_data["name"], "ZynBox")
        self.assertEqual(manifest_data["short_name"], "ZynBox")
        self.assertEqual(manifest_data["theme_color"], "#0b0b0f")
        self.assertEqual(manifest_data["background_color"], "#0b0b0f")
        self.assertEqual(manifest_data["icons"][0]["src"], "/static/img/zynbox-icon.svg")

        og_resp = self.client.get("/static/img/zynbox-og.svg")
        self.assertEqual(og_resp.status_code, 200)
        og_body = (b"".join(og_resp.streaming_content) if og_resp.streaming else og_resp.content).decode("utf-8")
        self.assertIn('width="1200"', og_body)
        self.assertIn('height="630"', og_body)

        css_resp = self.client.get("/static/css/zynbox.min.css")
        self.assertEqual(css_resp.status_code, 200)
        css_body = (b"".join(css_resp.streaming_content) if css_resp.streaming else css_resp.content).decode("utf-8")
        self.assertIn(".zyn-gradient", css_body)
        self.assertIn(".glass-card", css_body)
        self.assertIn(".max-w-6xl", css_body)

        js_resp = self.client.get("/static/js/zynbox-shell.js")
        self.assertEqual(js_resp.status_code, 200)
        js_body = (b"".join(js_resp.streaming_content) if js_resp.streaming else js_resp.content).decode("utf-8")
        self.assertNotIn("iframe.srcdoc", js_body)
        self.assertNotIn("iframe.contentWindow.document", js_body)
        self.assertNotIn("transformOrigin", js_body)
        self.assertIn("_enqueueAdSlot", js_body)
        self.assertIn("document.createElement('script')", js_body)
        self.assertIn("s2.onload", js_body)
        self.assertIn("s2.async = false;", js_body)
        self.assertIn("zyn-ad-stage", js_body)
        self.assertIn("overflow = 'visible'", js_body)
        self.assertIn("registerMobileBannerCandidate", js_body)
        self.assertIn("daa1a250f7642349825a434c3f995813", js_body)
        self.assertIn("(window.innerWidth || 0) < 768", js_body)
        # Social Bar / overlay pop-up scripts are permanently disabled (no-op)
        self.assertIn("injectOverlayScriptOnce()", js_body)
        self.assertNotIn("63a5e87106dec7f76306ce198274cc9c", js_body)
        self.assertNotIn("document.body.appendChild(s)", js_body)
        self.assertIn("width: 728, height: 90", js_body)
        self.assertIn("width: 300, height: 250", js_body)
        self.assertIn("isStandaloneOrMobile", js_body)
        self.assertIn("window.location.href = url", js_body)
        self.assertIn("navigator.serviceWorker.register('/sw.js'", js_body)
        # Ad banners must never auto-hide or collapse
        self.assertNotIn("_handleBlockedAdSlot", js_body)
        self.assertNotIn("_watchAdIframeFill", js_body)
        self.assertNotIn("_isAdIframeFilled", js_body)

    def test_speed_test_seo_page_and_homepage_dual_switcher(self):
        # 1. Dedicated /speed-test/ SEO page
        resp = self.client.get(reverse("speed_test"))
        self.assertEqual(resp.status_code, 200)
        html = resp.content.decode("utf-8")
        self.assertEqual(len(re.findall(r"<h1\b", html)), 1)
        self.assertIn('<link rel="canonical" href="http://testserver/speed-test/" />', html)
        self.assertIn('property="og:url" content="http://testserver/speed-test/"', html)
        self.assertIn("/static/js/speedtest.js", html)
        self.assertIn("zynSpeedTest()", html)
        self.assertIn("Test Again", html)
        self.assertIn("Ping", html)
        self.assertIn("Jitter", html)
        self.assertIn("Download", html)
        self.assertIn("Upload", html)

        graph = self._extract_jsonld_graph(html, "/speed-test/")
        graph_types = {entry["@type"] for entry in graph}
        self.assertIn("WebApplication", graph_types)
        self.assertIn("FAQPage", graph_types)
        self.assertIn("BreadcrumbList", graph_types)

        # 2. Homepage dual-mode switcher & embedded speed test widget
        home_resp = self.client.get("/")
        self.assertEqual(home_resp.status_code, 200)
        home_html = home_resp.content.decode("utf-8")
        self.assertEqual(len(re.findall(r"<h1\b", home_html)), 1)
        self.assertIn("activeTool = 'downloader'", home_html)
        self.assertIn("activeTool = 'speedtest'", home_html)
        self.assertIn("tool-card-downloader-active", home_html)
        self.assertIn("tool-card-speedtest-active", home_html)
        self.assertIn("ACTIVE", home_html)
        self.assertIn("OPEN", home_html)
        self.assertIn('data-ad-wrapper="top"', home_html)
        self.assertIn('data-ad-wrapper="mid"', home_html)
        self.assertIn('data-ad-wrapper="bottom"', home_html)
        self.assertIn('href="/speed-test/"', home_html)
        self.assertIn("/static/js/speedtest.js", home_html)
        self.assertIn("zynSpeedTest()", home_html)

        # 3. speedtest.js asset targets Cloudflare global edge (zero VPS load) and handles colo objects cleanly
        st_resp = self.client.get("/static/js/speedtest.js")
        self.assertEqual(st_resp.status_code, 200)
        st_body = (b"".join(st_resp.streaming_content) if st_resp.streaming else st_resp.content).decode("utf-8")
        self.assertIn("https://speed.cloudflare.com/__down", st_body)
        self.assertIn("https://speed.cloudflare.com/__up", st_body)
        self.assertIn("https://speed.cloudflare.com/meta", st_body)
        self.assertIn("rawColo.iata || rawColo.code", st_body)

    def test_pwa_service_worker_bypasses_api_auth_admin_media_and_downloads(self):
        resp = self.client.get("/sw.js")
        self.assertEqual(resp.status_code, 200)
        self.assertIn("javascript", resp["Content-Type"])
        self.assertEqual(resp.get("Service-Worker-Allowed"), "/")
        self.assertIn("no-cache", resp.get("Cache-Control", ""))
        sw_body = resp.content.decode("utf-8")
        self.assertIn("zynbox-pwa-v3", sw_body)
        self.assertIn("'/api/'", sw_body)
        self.assertIn("'/admin/'", sw_body)
        self.assertIn("'/accounts/'", sw_body)
        self.assertIn("'/media/'", sw_body)
        self.assertIn("pathLower.includes('download')", sw_body)
        self.assertIn("request.method !== 'GET'", sw_body)

    def test_ad_slot_script_containers_use_x_show_refs(self):
        resp = self.client.get("/")
        self.assertEqual(resp.status_code, 200)
        html = resp.content.decode("utf-8")
        self.assertIn('x-show="topBanner && topBanner.script_code" x-ref="topBannerScript"', html)
        self.assertIn('x-show="bottomBanner && bottomBanner.script_code" x-ref="bottomBannerScript"', html)
        self.assertIn('x-show="midBanner && midBanner.script_code" x-ref="midBannerScript"', html)
        self.assertIn('x-show="gateAd && gateAd.script_code" x-ref="downloadGateScript"', html)

    def test_download_app_cta_and_whatsapp_status_saver_funnel(self):
        # 1. Homepage contains prominent Download App (Android APK) CTAs & WhatsApp Status Saver card
        home_resp = self.client.get("/")
        self.assertEqual(home_resp.status_code, 200)
        home_html = home_resp.content.decode("utf-8")
        self.assertIn('href="/download-app/"', home_html)
        self.assertIn("Download App", home_html)
        self.assertIn("Android APK", home_html)
        self.assertIn('href="/whatsapp-status-saver/"', home_html)
        self.assertIn("WhatsApp Status Saver", home_html)
        self.assertIn("Get App", home_html)

        # Desktop top primary nav excludes DMCA (kept in mobile drawer & footer) to prevent 1366px overlap
        primary_nav_match = re.search(
            r'<nav aria-label="Primary Navigation"[^>]*>(.*?)</nav>',
            home_html,
            flags=re.DOTALL,
        )
        self.assertIsNotNone(primary_nav_match)
        self.assertNotIn("DMCA", primary_nav_match.group(1))
        self.assertIn("whitespace-nowrap", primary_nav_match.group(1))

        # App Download pop-up modal is restricted to mobile once per browser session (after 1.2s)
        self.assertIn("window.innerWidth < 768 || isMobileUA", home_html)
        self.assertIn("sessionStorage.getItem('zynbox_app_popup_dismissed')", home_html)
        self.assertIn("sessionStorage.setItem('zynbox_app_popup_dismissed', '1')", home_html)
        self.assertIn("1200", home_html)
        self.assertIn("window.location.pathname.startsWith('/download-app')", home_html)
        self.assertIn('aria-label="Close app download popup"', home_html)
        self.assertIn("Download ZynBox App (APK)", home_html)
        self.assertIn("No-Watermark Video Downloader", home_html)
        self.assertIn("WhatsApp &amp; Business Status Saver", home_html)
        self.assertIn("Built-in Speed Test", home_html)

        # 2. Dedicated SEO-indexed /whatsapp-status-saver/ page
        wa_resp = self.client.get(reverse("whatsapp_status_saver"))
        self.assertEqual(wa_resp.status_code, 200)
        wa_html = wa_resp.content.decode("utf-8")
        self.assertEqual(len(re.findall(r"<h1\b", wa_html)), 1)
        self.assertIn(
            '<link rel="canonical" href="http://testserver/whatsapp-status-saver/" />',
            wa_html,
        )
        self.assertIn(
            "Download and install our ZynBox Android App for WhatsApp &amp; WhatsApp Business Status Download",
            wa_html,
        )
        self.assertIn("Download App (APK)", wa_html)
        self.assertIn('href="/download-app/"', wa_html)
        self.assertIn('data-ad-wrapper="mid"', wa_html)

        graph = self._extract_jsonld_graph(wa_html, "/whatsapp-status-saver/")
        graph_types = {entry["@type"] for entry in graph}
        self.assertIn("WebApplication", graph_types)
        self.assertIn("FAQPage", graph_types)
        self.assertIn("BreadcrumbList", graph_types)

        # 3. /download-app/ serves active AppRelease APK directly & increments downloads_count
        with tempfile.TemporaryDirectory() as tmp_media:
            with override_settings(MEDIA_ROOT=tmp_media):
                apk_bytes = b"PK\x03\x04zynbox-test-apk-payload"
                release = AppRelease.objects.create(
                    version="1.0.0",
                    apk_file=SimpleUploadedFile(
                        "ZynBox-v1.0.0.apk",
                        apk_bytes,
                        content_type="application/vnd.android.package-archive",
                    ),
                    is_active=True,
                )
                dl_resp = self.client.get(reverse("download_app"))
                self.assertEqual(dl_resp.status_code, 200)
                self.assertEqual(dl_resp["Content-Type"], "application/vnd.android.package-archive")
                self.assertIn('filename="ZynBox-v1.0.0.apk"', dl_resp["Content-Disposition"])
                body = b"".join(dl_resp.streaming_content) if dl_resp.streaming else dl_resp.content
                self.assertEqual(body, apk_bytes)
                dl_resp.close()

                release.refresh_from_db()
                self.assertEqual(release.downloads_count, 1)

    def test_standard_http_security_headers_enforced_on_web_and_api_routes(self):
        self.assertEqual(settings.X_FRAME_OPTIONS, "DENY")
        self.assertTrue(settings.SECURE_CONTENT_TYPE_NOSNIFF)
        self.assertEqual(settings.SECURE_REFERRER_POLICY, "strict-origin-when-cross-origin")
        self.assertIn("django.middleware.security.SecurityMiddleware", settings.MIDDLEWARE)
        self.assertIn("django.middleware.clickjacking.XFrameOptionsMiddleware", settings.MIDDLEWARE)

        for path in (
            "/",
            "/speed-test/",
            "/whatsapp-status-saver/",
            "/download-app/",
            "/api/health/",
            "/api/ads/config/",
            "/api/app-version/",
        ):
            with self.subTest(path=path):
                resp = self.client.get(path)
                self.assertEqual(resp.status_code, 200)
                self.assertEqual(resp.get("X-Frame-Options"), "DENY")
                self.assertEqual(resp.get("X-Content-Type-Options"), "nosniff")
                self.assertEqual(resp.get("Referrer-Policy"), "strict-origin-when-cross-origin")

    def test_api_app_version_returns_active_release_metadata_json(self):
        # Empty state returns valid 200 JSON with safe defaults
        empty_resp = self.client.get(reverse("api_app_version"))
        self.assertEqual(empty_resp.status_code, 200)
        self.assertEqual(empty_resp.get("Cache-Control"), "no-store")
        self.assertIn("application/json", empty_resp["Content-Type"])
        empty_data = empty_resp.json()
        self.assertEqual(empty_data["latest_version"], "")
        self.assertEqual(empty_data["version_code"], 0)
        self.assertEqual(empty_data["download_url"], "https://zynbox.duckdns.org/download-app/")
        self.assertIs(empty_data["force_update"], False)

        # Active AppRelease metadata returns parsed version_code and formatted file_size_mb
        with tempfile.TemporaryDirectory() as tmp_media:
            with override_settings(MEDIA_ROOT=tmp_media):
                apk_bytes = b"PK\x03\x04" + (b"0" * 2048)
                AppRelease.objects.create(
                    version="1.0.3",
                    apk_file=SimpleUploadedFile(
                        "ZynBox-v1.0.3.apk",
                        apk_bytes,
                        content_type="application/vnd.android.package-archive",
                    ),
                    release_notes="In-app update check & performance improvements.",
                    is_active=True,
                )
                resp = self.client.get("/api/app-version/")
                self.assertEqual(resp.status_code, 200)
                self.assertEqual(resp.get("Cache-Control"), "no-store")
                data = resp.json()
                self.assertEqual(data["latest_version"], "1.0.3")
                self.assertEqual(data["version_code"], 4)
                self.assertEqual(data["file_size_mb"], "2 KB")
                self.assertEqual(
                    data["release_notes"],
                    "In-app update check & performance improvements.",
                )
                self.assertEqual(data["download_url"], "https://zynbox.duckdns.org/download-app/")
                self.assertIs(data["force_update"], False)

                # Newer 1.0.4 release increments version_code to 5
                AppRelease.objects.create(
                    version="1.0.4",
                    apk_file=SimpleUploadedFile(
                        "ZynBox-v1.0.4.apk",
                        apk_bytes,
                        content_type="application/vnd.android.package-archive",
                    ),
                    release_notes="Bug fixes.",
                    is_active=True,
                )
                resp_v4 = self.client.get("/api/app-version/")
                self.assertEqual(resp_v4.status_code, 200)
                data_v4 = resp_v4.json()
                self.assertEqual(data_v4["latest_version"], "1.0.4")
                self.assertEqual(data_v4["version_code"], 5)

    def test_sitemap_xml_is_indexable_without_noindex_and_robots_txt_allows_crawl(self):
        sitemap_resp = self.client.get("/sitemap.xml")
        self.assertEqual(sitemap_resp.status_code, 200)
        self.assertEqual(sitemap_resp["Content-Type"], "application/xml; charset=utf-8")
        robots_tag = sitemap_resp.get("X-Robots-Tag", "")
        self.assertEqual(robots_tag, "all")
        self.assertNotIn("noindex", robots_tag.lower())

        root = ET.fromstring(sitemap_resp.content)
        ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        locs = [node.findtext("sm:loc", default="", namespaces=ns) for node in root.findall("sm:url", ns)]
        self.assertGreaterEqual(len(locs), 15)
        self.assertIn("http://testserver/", locs)

        robots_resp = self.client.get("/robots.txt")
        self.assertEqual(robots_resp.status_code, 200)
        self.assertNotIn("noindex", (robots_resp.get("X-Robots-Tag") or "").lower())
        self.assertIn("Allow: /", robots_resp.content.decode("utf-8"))
        self.assertIn("Sitemap: http://testserver/sitemap.xml", robots_resp.content.decode("utf-8"))

    def test_html_pages_and_ads_api_prevent_stale_browser_caching(self):
        expected_cc = "no-cache, no-store, must-revalidate"
        for path in (
            "/",
            "/speed-test/",
            "/whatsapp-status-saver/",
            "/download-app/",
            "/api/ads/?platform=web",
            "/api/ads/config/",
        ):
            with self.subTest(path=path):
                resp = self.client.get(path)
                self.assertEqual(resp.status_code, 200)
                self.assertEqual(resp.get("Cache-Control"), expected_cc)
                self.assertEqual(resp.get("Pragma"), "no-cache")




