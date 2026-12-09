"""Dedicated rate throttles (hourly + per-IP burst) for the Social Media Video Downloader API."""
from rest_framework.throttling import AnonRateThrottle, SimpleRateThrottle, UserRateThrottle


class DownloaderAnonRateThrottle(AnonRateThrottle):
    scope = "downloader_anon"


class DownloaderUserRateThrottle(UserRateThrottle):
    scope = "downloader_user"


class DownloaderIPRateThrottle(SimpleRateThrottle):
    """Per-IP burst throttle (default 15 requests/minute) on /api/download/info/ and /prepare/."""

    scope = "downloader_ip_burst"

    def get_cache_key(self, request, view):
        ident = self.get_ident(request)
        if not ident:
            return None
        return self.cache_format % {
            "scope": self.scope,
            "ident": ident,
        }
