"""Django Admin configuration for ZynBox Android App Releases."""
from django.contrib import admin

from .models import AppRelease


@admin.register(AppRelease)
class AppReleaseAdmin(admin.ModelAdmin):
    list_display = ("version", "is_active", "downloads_count", "apk_file", "created_at")
    list_filter = ("is_active", "created_at")
    search_fields = ("version", "release_notes")
    readonly_fields = ("downloads_count", "created_at")
    ordering = ("-created_at", "-id")
