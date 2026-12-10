"""URL routes for ZynBox web pages (App Download, WhatsApp Status Saver, Speed Test, History, Guides, Legal)."""
from django.urls import path

from .views import (
    app_version_view,
    dmca_view,
    download_app_view,
    history_view,
    how_to_use_view,
    platforms_view,
    privacy_view,
    speed_test_view,
    terms_view,
    whatsapp_status_saver_view,
)

urlpatterns = [
    path("api/app-version/", app_version_view, name="api_app_version"),
    path("download-app/", download_app_view, name="download_app"),
    path("whatsapp-status-saver/", whatsapp_status_saver_view, name="whatsapp_status_saver"),
    path("speed-test/", speed_test_view, name="speed_test"),
    path("history/", history_view, name="web-history"),
    path("how-to-use/", how_to_use_view, name="web-how-to-use"),
    path("platforms/", platforms_view, name="web-platforms"),
    path("privacy/", privacy_view, name="web-privacy"),
    path("dmca/", dmca_view, name="web-dmca"),
    path("terms/", terms_view, name="web-terms"),
]
