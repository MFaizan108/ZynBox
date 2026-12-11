"""Root URL configuration for ZynBox All-in-One Video & Audio Downloader."""
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.contrib.sitemaps.views import sitemap
from django.http import HttpResponse
from django.urls import include, path
from django.utils import timezone
from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularRedocView,
    SpectacularSwaggerView,
)
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from apps.downloader.seo_urls import seo_urlpatterns
from apps.downloader.views import downloader_page_view
from zynbox.sitemaps import StaticPagesSitemap


def service_worker_view(request):
    """Serve PWA Service Worker from root scope (/sw.js) with no-cache headers."""
    sw_path = settings.BASE_DIR / "static" / "sw.js"
    content = sw_path.read_text(encoding="utf-8") if sw_path.is_file() else ""
    response = HttpResponse(content, content_type="application/javascript; charset=utf-8")
    response["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response["Service-Worker-Allowed"] = "/"
    return response


def google_site_verification_view(request):
    """Serve Google Search Console HTML verification token at site root."""
    return HttpResponse(
        "google-site-verification: google86d4628478adf123.html",
        content_type="text/html; charset=utf-8",
    )


def robots_txt_view(request):
    """Serve clean Technical SEO robots.txt with dynamic Sitemap host URL."""
    lines = [
        "User-agent: *",
        "Allow: /",
        "Disallow: /admin/",
        "Disallow: /api/",
        "",
        f"Sitemap: {request.scheme}://{request.get_host()}/sitemap.xml",
        "",
    ]
    return HttpResponse("\n".join(lines), content_type="text/plain; charset=utf-8")


sitemaps = {
    "static": StaticPagesSitemap,
}


def sitemap_xml_view(request):
    """Serve XML Sitemap with explicit UTF-8 XML Content-Type and X-Robots-Tag: all (zero noindex)."""
    response = sitemap(request, sitemaps=sitemaps)
    if hasattr(response, "render"):
        response.render()
    response["Content-Type"] = "application/xml; charset=utf-8"
    response["X-Robots-Tag"] = "all"
    response["Cache-Control"] = "no-cache, no-store, must-revalidate"
    return response


@api_view(["GET"])
@permission_classes([AllowAny])
def health_check(request):
    """Lightweight health check endpoint for web, mobile, and load balancers."""
    return Response(
        {
            "status": "ok",
            "service": "ZynBox Downloader API",
            "version": "2.0.0",
            "timestamp": timezone.now().isoformat(),
        }
    )


admin.site.site_header = "ZynBox Downloader Administration"
admin.site.site_title = "ZynBox Admin Portal"
admin.site.index_title = "Welcome to ZynBox Video Downloader Management"

urlpatterns = [
    path("admin/", admin.site.urls),
    # PWA Service Worker (root scope)
    path("sw.js", service_worker_view, name="pwa-service-worker"),
    # Technical SEO Endpoints
    path(
        "google86d4628478adf123.html",
        google_site_verification_view,
        name="google-site-verification",
    ),
    path("robots.txt", robots_txt_view, name="robots-txt"),
    path("sitemap.xml", sitemap_xml_view, name="django.contrib.sitemaps.views.sitemap"),
    # Health check
    path("api/health/", health_check, name="health-check"),
    # OpenAPI / Swagger docs
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"),
    path("api/redoc/", SpectacularRedocView.as_view(url_name="schema"), name="redoc"),
    # Social Login & Account Pages (django-allauth: Google & Facebook)
    path("accounts/", include("allauth.urls")),
    # Core API modules
    path("api/auth/", include("apps.users.urls")),
    path("api/download/", include("apps.downloader.urls")),
    path("api/ads/", include("apps.ads.urls")),
    # Main Landing Page -> All-in-One Video Downloader directly from apps/downloader/
    path("", downloader_page_view, name="web-downloader"),
    path("downloader/", downloader_page_view, name="web-downloader-alias"),
    # Dedicated High-Intent Platform SEO Landing Pages
    *seo_urlpatterns,
    # Static / Guide / Legal Web Pages (History, How to Use, Platforms, Privacy, DMCA, Terms)
    path("", include("apps.web.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
