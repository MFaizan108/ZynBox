"""Admin-controlled AdSlot model serving banner, interstitial, and pre-roll ads to Web and Android."""
from django.db import models
from django.db.models import Q
from django.utils import timezone


class AdType(models.TextChoices):
    BANNER = "banner", "Banner Ad"
    INTERSTITIAL = "interstitial", "Interstitial Ad"
    PREROLL = "preroll", "Pre-roll Video Ad"


class AdPlatform(models.TextChoices):
    WEB = "web", "Web Frontend"
    ANDROID = "android", "Android Mobile App"
    BOTH = "both", "Web & Android"


class AdNetwork(models.TextChoices):
    CUSTOM = "custom", "Custom / Direct Sponsor"
    ADSENSE = "adsense", "Google AdSense"
    ADMOB = "admob", "Google AdMob"
    VAST = "vast", "VAST / VMAP Video Tag"
    APPLOVIN = "applovin", "AppLovin MAX"
    UNITY = "unity", "Unity Ads"


class AdSlotQuerySet(models.QuerySet):
    def active_now(self):
        now = timezone.now()
        return self.filter(is_active=True).filter(
            Q(start_at__isnull=True) | Q(start_at__lte=now),
            Q(end_at__isnull=True) | Q(end_at__gte=now),
        )

    def for_client(self, platform: str | None = None, is_premium: bool = False):
        qs = self.active_now()
        if platform in {AdPlatform.WEB, AdPlatform.ANDROID}:
            qs = qs.filter(platform__in=[platform, AdPlatform.BOTH])
        if is_premium:
            qs = qs.filter(show_to_premium=True)
        return qs.order_by("priority", "-updated_at")


class AdSlot(models.Model):
    """
    Dynamically configured advertisement placement managed through Django Admin
    or Staff API, consumed by both the Web frontend and Android mobile app.
    """

    name = models.CharField(max_length=120)
    slot_key = models.SlugField(
        max_length=100,
        unique=True,
        help_text="Stable placement identifier (e.g. 'home_top_banner', 'player_preroll', 'download_interstitial').",
    )
    ad_type = models.CharField(max_length=20, choices=AdType.choices, db_index=True)
    platform = models.CharField(
        max_length=16,
        choices=AdPlatform.choices,
        default=AdPlatform.BOTH,
        db_index=True,
    )
    ad_network = models.CharField(
        max_length=20,
        choices=AdNetwork.choices,
        default=AdNetwork.CUSTOM,
    )
    ad_unit_id = models.CharField(
        max_length=255,
        blank=True,
        default="",
        help_text="Mobile SDK Ad Unit ID (e.g. AdMob ca-app-pub-... or AppLovin Unit ID).",
    )
    script_code = models.TextField(
        blank=True,
        default="",
        help_text="HTML/JS ad script tag for Web banners or interstitial overlays.",
    )
    ad_url = models.URLField(
        max_length=2000,
        blank=True,
        default="",
        help_text="VAST/VMAP XML tag URL, direct pre-roll video URL (.mp4/.m3u8), or banner image URL.",
    )
    click_url = models.URLField(
        max_length=2000,
        blank=True,
        default="",
        help_text="Optional click-through landing URL for direct/house sponsor ads.",
    )
    skip_after_seconds = models.PositiveSmallIntegerField(
        default=5,
        help_text="Seconds before skip button activates on pre-roll video ads (0 = unskippable).",
    )
    frequency_cap_minutes = models.PositiveSmallIntegerField(
        default=0,
        help_text="Minimum minutes between impressions per user on client side (0 = unlimited).",
    )
    priority = models.PositiveSmallIntegerField(
        default=10,
        help_text="Lower number = higher priority when multiple slots match.",
    )
    show_to_premium = models.BooleanField(
        default=False,
        help_text="Keep unchecked to deliver an ad-free experience for premium subscribers.",
    )
    is_active = models.BooleanField(default=True, db_index=True)
    start_at = models.DateTimeField(null=True, blank=True)
    end_at = models.DateTimeField(null=True, blank=True)
    impressions_count = models.PositiveBigIntegerField(default=0)
    clicks_count = models.PositiveBigIntegerField(default=0)
    extra_config = models.JSONField(
        default=dict,
        blank=True,
        help_text="Optional JSON client settings (e.g. {'width': 728, 'height': 90, 'refresh_seconds': 60}).",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = AdSlotQuerySet.as_manager()

    class Meta:
        ordering = ["priority", "ad_type", "slot_key"]
        indexes = [
            models.Index(fields=["is_active", "platform", "ad_type"], name="idx_adslot_delivery"),
        ]

    @property
    def ctr_percent(self) -> float:
        if not self.impressions_count:
            return 0.0
        return round((self.clicks_count / self.impressions_count) * 100.0, 2)

    def __str__(self):
        return f"{self.name} [{self.slot_key}] ({self.ad_type} / {self.platform})"
