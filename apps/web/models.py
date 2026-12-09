"""Models for ZynBox Web Frontend (Android APK release distribution)."""
from django.db import models


class AppRelease(models.Model):
    """Represents a downloadable ZynBox Android APK release served at /download-app/."""

    version = models.CharField(
        max_length=32,
        help_text="Semantic version number (e.g. 1.0.0).",
    )
    apk_file = models.FileField(
        upload_to="apk/",
        help_text="Release-signed Android APK binary.",
    )
    release_notes = models.TextField(blank=True, default="")
    is_active = models.BooleanField(default=True, db_index=True)
    downloads_count = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "Android App Release"
        verbose_name_plural = "Android App Releases"

    def __str__(self) -> str:
        status = "Active" if self.is_active else "Inactive"
        return f"ZynBox Android v{self.version} ({status})"

    @property
    def download_filename(self) -> str:
        clean_version = self.version.lstrip("vV").strip() or "latest"
        return f"ZynBox-v{clean_version}.apk"

    @property
    def file_size_label(self) -> str:
        try:
            if self.apk_file and self.apk_file.storage.exists(self.apk_file.name):
                size_bytes = self.apk_file.size
                if size_bytes >= 1024 * 1024:
                    return f"{size_bytes / (1024 * 1024):.1f} MB"
                if size_bytes >= 1024:
                    return f"{size_bytes / 1024:.0f} KB"
                return f"{size_bytes} B"
        except Exception:
            pass
        return ""
