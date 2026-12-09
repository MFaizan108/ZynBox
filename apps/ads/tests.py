"""Tests for the Ad Management System (Banner & Interstitial AdSlots)."""
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from .models import AdNetwork, AdPlatform, AdSlot, AdType


class AdManagementTests(APITestCase):
    def setUp(self):
        self.web_top_banner = AdSlot.objects.create(
            name="Web Top Header Banner",
            slot_key="web_top_banner",
            ad_type=AdType.BANNER,
            platform=AdPlatform.WEB,
            ad_network=AdNetwork.CUSTOM,
            script_code="<div>Top Banner</div>",
            priority=1,
            is_active=True,
        )
        self.mid_banner = AdSlot.objects.create(
            name="Downloader Mid Banner",
            slot_key="downloader_mid_banner",
            ad_type=AdType.BANNER,
            platform=AdPlatform.WEB,
            ad_network=AdNetwork.CUSTOM,
            script_code="<div>Mid Banner</div>",
            priority=2,
            is_active=True,
        )
        self.interstitial = AdSlot.objects.create(
            name="Downloader 5s Interstitial Gate",
            slot_key="downloader_interstitial_gate",
            ad_type=AdType.INTERSTITIAL,
            platform=AdPlatform.BOTH,
            ad_network=AdNetwork.CUSTOM,
            script_code="<div>Interstitial Gate</div>",
            skip_after_seconds=5,
            priority=1,
            is_active=True,
        )

    def test_placement_filter_returns_banners_and_interstitials(self):
        url = reverse("ads-active-list")

        banner_resp = self.client.get(url, {"placement": "banner", "platform": "web"})
        self.assertEqual(banner_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(banner_resp.data["count"], 2)

        gate_resp = self.client.get(url, {"placement": "interstitial", "platform": "web"})
        self.assertEqual(gate_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(gate_resp.data["count"], 1)
        self.assertEqual(gate_resp.data["ads"][0]["slot_key"], "downloader_interstitial_gate")

    def test_ad_config_filters_by_platform(self):
        url = reverse("ads-client-config")
        resp = self.client.get(url, {"platform": "android"})
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(len(resp.data["by_type"]["interstitial"]), 1)
        self.assertEqual(len(resp.data["by_type"]["banner"]), 0)

    def test_ad_impression_and_click_tracking(self):
        track_url = reverse("ads-track-event", kwargs={"pk": self.web_top_banner.pk})
        r1 = self.client.post(track_url, {"event_type": "impression"}, format="json")
        r2 = self.client.post(track_url, {"event_type": "click"}, format="json")
        self.assertEqual(r1.status_code, status.HTTP_200_OK)
        self.assertEqual(r2.status_code, status.HTTP_200_OK)
        self.web_top_banner.refresh_from_db()
        self.assertEqual(self.web_top_banner.impressions_count, 1)
        self.assertEqual(self.web_top_banner.clicks_count, 1)
