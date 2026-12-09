"""URL routes for the Social Media Video & Audio Downloader API."""
from django.urls import path

from .views import (
    DownloadHistoryClearView,
    DownloadHistoryDeleteView,
    DownloadHistoryListView,
    SupportedPlatformsView,
    VideoExtractView,
    VideoPrepareMergeView,
    VideoStreamProxyView,
)

urlpatterns = [
    path("info/", VideoExtractView.as_view(), name="downloader-info"),
    path("extract/", VideoExtractView.as_view(), name="downloader-extract"),
    path("prepare/", VideoPrepareMergeView.as_view(), name="downloader-prepare"),
    path("stream/", VideoStreamProxyView.as_view(), name="downloader-stream"),
    path("platforms/", SupportedPlatformsView.as_view(), name="downloader-platforms"),
    path("history/", DownloadHistoryListView.as_view(), name="downloader-history-list"),
    path("history/clear/", DownloadHistoryClearView.as_view(), name="downloader-history-clear"),
    path("history/<int:pk>/", DownloadHistoryDeleteView.as_view(), name="downloader-history-delete"),
]
