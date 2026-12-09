"""Template context processors exposing OAuth readiness and global Technical SEO context."""
from django.conf import settings

from apps.downloader.seo import (
    CORE_PLATFORM_SEO_LINKS,
    HOME_SEO,
    LONGTAIL_PLATFORM_SEO_LINKS,
    PLATFORM_SEO_NAV_LIST,
    build_absolute_canonical,
    build_jsonld_schema,
    build_og_image_url,
)

NOINDEX_PATH_PREFIXES = ("/history/", "/accounts/")


def zynbox_context(request):
    google_enabled = bool(
        getattr(settings, "GOOGLE_CLIENT_ID", "") and getattr(settings, "GOOGLE_CLIENT_SECRET", "")
    )
    facebook_enabled = bool(
        getattr(settings, "FACEBOOK_APP_ID", "") and getattr(settings, "FACEBOOK_APP_SECRET", "")
    )
    is_noindex = any(request.path.startswith(prefix) for prefix in NOINDEX_PATH_PREFIXES)
    return {
        "google_oauth_enabled": google_enabled,
        "facebook_oauth_enabled": facebook_enabled,
        "canonical_url": build_absolute_canonical(request),
        "og_image_url": build_og_image_url(request),
        "meta_robots": "noindex, nofollow" if is_noindex else "index, follow",
        "platform_seo_links": PLATFORM_SEO_NAV_LIST,
        "core_platform_seo_links": CORE_PLATFORM_SEO_LINKS,
        "longtail_platform_seo_links": LONGTAIL_PLATFORM_SEO_LINKS,
        "default_jsonld_schema": build_jsonld_schema(
            request,
            name=HOME_SEO["title"],
            description=HOME_SEO["description"],
            faqs=HOME_SEO["faqs"],
            features=HOME_SEO["features"],
        ),
    }
