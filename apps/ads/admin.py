"""Admin panel for managing AdSlots across Web and Android platforms."""
from django.contrib import admin

from .models import AdSlot


@admin.register(AdSlot)
class AdSlotAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "slot_key",
        "ad_type",
        "platform",
        "ad_network",
        "priority",
        "is_active",
        "impressions_count",
        "clicks_count",
        "ctr_percent",
    )
    list_filter = ("ad_type", "platform", "ad_network", "is_active", "show_to_premium")
    search_fields = ("name", "slot_key", "ad_unit_id", "ad_url")
    list_editable = ("priority", "is_active")
    readonly_fields = ("impressions_count", "clicks_count", "created_at", "updated_at")
    fieldsets = (
        (
            "Placement & Targeting",
            {
                "fields": (
                    "name",
                    "slot_key",
                    "ad_type",
                    "platform",
                    "ad_network",
                    "priority",
                    "is_active",
                    "show_to_premium",
                )
            },
        ),
        (
            "Ad Creative & SDK Identifiers",
            {
                "fields": (
                    "ad_unit_id",
                    "script_code",
                    "ad_url",
                    "click_url",
                    "skip_after_seconds",
                    "frequency_cap_minutes",
                    "extra_config",
                )
            },
        ),
        (
            "Schedule & Performance",
            {
                "fields": (
                    "start_at",
                    "end_at",
                    "impressions_count",
                    "clicks_count",
                    "created_at",
                    "updated_at",
                )
            },
        ),
    )
