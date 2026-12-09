"""Crawl-budget optimization middleware for ZynBox."""

NOINDEX_PATH_PREFIXES = ("/history/", "/accounts/")


class CrawlBudgetNoIndexMiddleware:
    """Attach X-Robots-Tag: noindex, nofollow on private/auth pages so Googlebot focuses on public SEO routes."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        if any(request.path.startswith(prefix) for prefix in NOINDEX_PATH_PREFIXES):
            response["X-Robots-Tag"] = "noindex, nofollow"
        return response
