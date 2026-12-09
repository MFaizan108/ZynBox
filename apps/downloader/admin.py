"""Admin interface for monitoring Downloader extraction logs and user DownloadHistory."""
from django.contrib import admin

from .models import DownloadHistory, ExtractionLog


@admin.register(ExtractionLog)
class ExtractionLogAdmin(admin.ModelAdmin):
    list_display = ("platform", "media_title", "success", "user", "client_ip", "created_at")
    list_filter = ("platform", "success", "created_at")
    search_fields = ("source_url", "media_title", "error_message", "client_ip")
    readonly_fields = (
        "user",
        "platform",
        "source_url",
        "media_title",
        "success",
        "error_message",
        "client_ip",
        "created_at",
    )

    def has_add_permission(self, request):
        return False


@admin.register(DownloadHistory)
class DownloadHistoryAdmin(admin.ModelAdmin):
    list_display = ("user", "title", "platform", "created_at")
    list_filter = ("platform", "created_at")
    search_fields = ("user__email", "user__username", "title", "url")
    readonly_fields = ("created_at",)
