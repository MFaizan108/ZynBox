"""URL routes for ZynBox web pages (History, How to Use, Platforms, Privacy, DMCA, Terms)."""
from django.urls import path

from .views import (
    dmca_view,
    history_view,
    how_to_use_view,
    platforms_view,
    privacy_view,
    terms_view,
)

urlpatterns = [
    path("history/", history_view, name="web-history"),
    path("how-to-use/", how_to_use_view, name="web-how-to-use"),
    path("platforms/", platforms_view, name="web-platforms"),
    path("privacy/", privacy_view, name="web-privacy"),
    path("dmca/", dmca_view, name="web-dmca"),
    path("terms/", terms_view, name="web-terms"),
]
