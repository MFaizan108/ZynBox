"""Serializers for public ad slot delivery, analytics tracking, and admin management."""
from rest_framework import serializers

from .models import AdSlot


class AdSlotPublicSerializer(serializers.ModelSerializer):
    """Lightweight payload delivered to Web and Android clients."""

    class Meta:
        model = AdSlot
        fields = (
            "id",
            "name",
            "slot_key",
            "ad_type",
            "platform",
            "ad_network",
            "ad_unit_id",
            "script_code",
            "ad_url",
            "click_url",
            "skip_after_seconds",
            "frequency_cap_minutes",
            "priority",
            "extra_config",
        )


class AdSlotManageSerializer(serializers.ModelSerializer):
    ctr_percent = serializers.FloatField(read_only=True)

    class Meta:
        model = AdSlot
        fields = (
            "id",
            "name",
            "slot_key",
            "ad_type",
            "platform",
            "ad_network",
            "ad_unit_id",
            "script_code",
            "ad_url",
            "click_url",
            "skip_after_seconds",
            "frequency_cap_minutes",
            "priority",
            "show_to_premium",
            "is_active",
            "start_at",
            "end_at",
            "impressions_count",
            "clicks_count",
            "ctr_percent",
            "extra_config",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "impressions_count", "clicks_count", "ctr_percent", "created_at", "updated_at")


class AdTrackEventSerializer(serializers.Serializer):
    event_type = serializers.ChoiceField(choices=["impression", "click"])
