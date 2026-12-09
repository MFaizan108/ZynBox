"""Dynamic XML Sitemap configuration for ZynBox Technical SEO."""
from django.contrib.sitemaps import Sitemap
from django.urls import reverse
from django.utils import timezone


class StaticPagesSitemap(Sitemap):
    """Lists ZynBox's homepage, all 10 platform/long-tail SEO landing pages, guides, and legal pages."""

    changefreq = "weekly"

    _ROUTES: tuple[tuple[str, float], ...] = (
        ("web-downloader", 1.0),
        ("speed_test", 0.9),
        ("whatsapp_status_saver", 0.9),
        # 5 Core Platform Landing Pages
        ("seo-tiktok-downloader", 0.9),
        ("seo-instagram-downloader", 0.9),
        ("seo-youtube-downloader", 0.9),
        ("seo-facebook-downloader", 0.9),
        ("seo-twitter-downloader", 0.9),
        # 5 Long-Tail SEO Landing Pages
        ("seo-youtube-mp3-converter", 0.9),
        ("seo-youtube-shorts-downloader", 0.9),
        ("seo-instagram-story-saver", 0.9),
        ("seo-pinterest-video-downloader", 0.9),
        ("seo-reddit-video-downloader", 0.9),
        # Guides & Legal Pages
        ("web-how-to-use", 0.8),
        ("web-platforms", 0.8),
        ("web-dmca", 0.5),
        ("web-privacy", 0.5),
        ("web-terms", 0.4),
    )

    def items(self):
        return [route_name for route_name, _ in self._ROUTES]

    def location(self, item: str) -> str:
        return reverse(item)

    def priority(self, item: str) -> float:
        return dict(self._ROUTES).get(item, 0.5)

    def lastmod(self, item: str):
        return timezone.now().date()
