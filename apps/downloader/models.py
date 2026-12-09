"""Lightweight analytics model for downloader requests (no media files are ever stored)."""
from django.conf import settings
from django.db import models


class SupportedPlatform(models.TextChoices):
    YOUTUBE = "youtube", "YouTube"
    TIKTOK = "tiktok", "TikTok"
    INSTAGRAM = "instagram", "Instagram"
    FACEBOOK = "facebook", "Facebook"
    TWITTER = "twitter", "X (Twitter)"
    PINTEREST = "pinterest", "Pinterest"
    REDDIT = "reddit", "Reddit"


class ExtractionLog(models.Model):
    """
    Records extraction telemetry (platform, status, title) for rate monitoring
    and debugging. Video/audio files are NEVER written to server storage.
    """

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="extraction_logs",
    )
    platform = models.CharField(max_length=20, choices=SupportedPlatform.choices, db_index=True)
    source_url = models.URLField(max_length=2000)
    media_title = models.CharField(max_length=300, blank=True, default="")
    success = models.BooleanField(default=True, db_index=True)
    error_message = models.CharField(max_length=500, blank=True, default="")
    client_ip = models.GenericIPAddressField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        state = "OK" if self.success else "ERR"
        return f"[{state}] {self.platform} - {self.media_title or self.source_url[:60]}"


class DownloadHistory(models.Model):
    """
    Zero-storage download history storing ONLY text metadata (URL, title, external
    thumbnail URL, platform, timestamp). Automatically capped to the latest 25 entries
    per user so database storage stays negligible.
    """

    MAX_ENTRIES_PER_USER = 25

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="download_history",
    )
    url = models.URLField(max_length=2000)
    title = models.CharField(max_length=300)
    thumbnail_url = models.URLField(max_length=2000, blank=True, default="")
    platform = models.CharField(max_length=20, choices=SupportedPlatform.choices, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        verbose_name_plural = "Download histories"
        ordering = ["-created_at", "-id"]
        indexes = [
            models.Index(fields=["user", "-created_at"], name="idx_dl_history_user_recent"),
        ]

    @classmethod
    def record_for_user(
        cls,
        user,
        *,
        url: str,
        title: str,
        thumbnail_url: str = "",
        platform: str = SupportedPlatform.YOUTUBE,
    ):
        """Record a metadata-only download history item and prune entries beyond 25."""
        if not user or not getattr(user, "is_authenticated", False):
            return None

        clean_url = (url or "").strip()[:2000]
        if not clean_url:
            return None

        # Replace any older entry for the same URL so re-downloads move to the top
        cls.objects.filter(user=user, url=clean_url).delete()

        entry = cls.objects.create(
            user=user,
            url=clean_url,
            title=(title or "Untitled Video").strip()[:300],
            thumbnail_url=(thumbnail_url or "").strip()[:2000],
            platform=platform,
        )

        # Enforce 25-entry cap per user by pruning older rows
        keep_ids = list(
            cls.objects.filter(user=user)
            .order_by("-created_at", "-id")
            .values_list("id", flat=True)[: cls.MAX_ENTRIES_PER_USER]
        )
        cls.objects.filter(user=user).exclude(id__in=keep_ids).delete()
        return entry

    def __str__(self):
        return f"{self.user.username} - {self.title[:50]} ({self.platform})"
