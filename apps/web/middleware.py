"""Crawl-budget optimization and HTML/Ad anti-stale-cache middleware for ZynBox."""

NOINDEX_PATH_PREFIXES = ("/history/", "/accounts/")
NO_CACHE_VALUE = "no-cache, no-store, must-revalidate"


class CrawlBudgetNoIndexMiddleware:
    """Attach X-Robots-Tag: noindex, nofollow on private/auth pages and prevent stale HTML/ads caching."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        if any(request.path.startswith(prefix) for prefix in NOINDEX_PATH_PREFIXES):
            response["X-Robots-Tag"] = "noindex, nofollow"

        content_type = (response.get("Content-Type") or "").lower()
        is_html = content_type.startswith("text/html")
        is_ads_api = request.path.startswith("/api/ads/")
        if is_html or is_ads_api:
            response["Cache-Control"] = NO_CACHE_VALUE
            response["Pragma"] = "no-cache"
        return response
