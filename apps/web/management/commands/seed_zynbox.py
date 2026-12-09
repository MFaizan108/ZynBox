"""
Management command to seed ZynBox with active AdSlot placements for
out-of-the-box monetization across the All-in-One Video & Audio Downloader.

Usage:
    python manage.py seed_zynbox
"""
from django.core.management.base import BaseCommand

from apps.ads.models import AdNetwork, AdPlatform, AdSlot, AdType

INTERSTITIAL_HTML = """
<div style="width:100%;max-width:460px;padding:18px 20px;border-radius:16px;background:linear-gradient(135deg,#181128 0%,#26112b 55%,#141122 100%);border:1px solid rgba(236,72,153,0.45);text-align:left;font-family:Poppins,sans-serif;color:#f4f4f8;">
  <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:8px;">
    <span style="font-size:10px;font-weight:800;letter-spacing:0.08em;text-transform:uppercase;padding:3px 9px;border-radius:6px;background:linear-gradient(135deg,#ec4899,#8b5cf6);color:#fff;">Sponsored</span>
    <span style="font-size:11px;color:#f472b6;font-weight:600;">ZynBox Pro</span>
  </div>
  <div style="font-size:16px;font-weight:800;line-height:1.35;color:#ffffff;">Unlock Ad-Free Instant HD &amp; MP3 Downloads</div>
  <p style="font-size:12px;color:#d4d4d8;margin:6px 0 12px 0;line-height:1.45;">
    Replace this interstitial creative anytime in Django Admin (/admin/ads/adslot/) with your AdSense, sponsor, or affiliate tag.
  </p>
  <a href="https://example.com" target="_blank" rel="noopener noreferrer"
     style="display:inline-block;padding:8px 16px;border-radius:10px;background:linear-gradient(135deg,#ec4899,#8b5cf6);color:#fff;font-size:12px;font-weight:700;text-decoration:none;">
    Learn More &rarr;
  </a>
</div>
""".strip()

TOP_BANNER_HTML = """
<a href="https://example.com" target="_blank" rel="noopener noreferrer"
   style="display:flex;align-items:center;justify-content:space-between;gap:16px;width:100%;max-width:728px;margin:0 auto;padding:12px 18px;border-radius:14px;background:linear-gradient(90deg,#171026 0%,#2a112c 50%,#141225 100%);border:1px solid rgba(236,72,153,0.35);text-decoration:none;font-family:Poppins,sans-serif;color:#fff;">
  <div style="text-align:left;">
    <div style="font-size:10px;font-weight:800;text-transform:uppercase;letter-spacing:0.08em;color:#f472b6;">Featured Sponsor &middot; Top Banner</div>
    <div style="font-size:14px;font-weight:800;color:#ffffff;margin-top:2px;">Fast Cloud VPN &amp; High-Speed Media Saver for Web &amp; Mobile</div>
  </div>
  <span style="flex-shrink:0;padding:7px 14px;border-radius:10px;background:linear-gradient(135deg,#ec4899,#8b5cf6);color:#fff;font-size:12px;font-weight:700;">
    Try Free &nearr;
  </span>
</a>
""".strip()

MID_BANNER_HTML = """
<a href="https://example.com" target="_blank" rel="noopener noreferrer"
   style="display:flex;align-items:center;justify-content:space-between;gap:16px;width:100%;max-width:728px;margin:0 auto;padding:14px 20px;border-radius:14px;background:linear-gradient(90deg,#1a122e 0%,#2b1233 55%,#1f1024 100%);border:1px solid rgba(139,92,246,0.45);text-decoration:none;font-family:Poppins,sans-serif;color:#fff;">
  <div style="text-align:left;">
    <div style="font-size:10px;font-weight:800;text-transform:uppercase;letter-spacing:0.08em;color:#c084fc;">Partner Spotlight &middot; Mid Banner</div>
    <div style="font-size:14px;font-weight:800;color:#ffffff;margin-top:2px;">Edit &amp; Compress Your Downloaded Videos in Seconds &mdash; No Watermark</div>
  </div>
  <span style="flex-shrink:0;padding:7px 14px;border-radius:10px;background:linear-gradient(135deg,#8b5cf6,#ec4899);color:#fff;font-size:12px;font-weight:700;">
    Explore &nearr;
  </span>
</a>
""".strip()

BOTTOM_BANNER_HTML = """
<a href="https://example.com" target="_blank" rel="noopener noreferrer"
   style="display:flex;align-items:center;justify-content:space-between;gap:16px;width:100%;max-width:728px;margin:0 auto;padding:12px 18px;border-radius:14px;background:linear-gradient(90deg,#131325 0%,#241236 50%,#261124 100%);border:1px solid rgba(139,92,246,0.35);text-decoration:none;font-family:Poppins,sans-serif;color:#fff;">
  <div style="text-align:left;">
    <div style="font-size:10px;font-weight:800;text-transform:uppercase;letter-spacing:0.08em;color:#a78bfa;">ZynBox Android &middot; Bottom Banner</div>
    <div style="font-size:14px;font-weight:800;color:#ffffff;margin-top:2px;">Save Reels, TikToks &amp; Shorts Directly on Android with ZynBox App</div>
  </div>
  <span style="flex-shrink:0;padding:7px 14px;border-radius:10px;background:linear-gradient(135deg,#ec4899,#8b5cf6);color:#fff;font-size:12px;font-weight:700;">
    Get App &nearr;
  </span>
</a>
""".strip()


class Command(BaseCommand):
    help = "Seed active AdSlot placements for the ZynBox All-in-One Video & Audio Downloader."

    def handle(self, *args, **options):
        self.stdout.write(self.style.MIGRATE_HEADING("=== Seeding ZynBox Ad Slots ==="))

        # Disable any legacy pre-roll video ad slots from before the downloader refactor
        AdSlot.objects.filter(slot_key="default_player_preroll").delete()

        ad_specs = [
            {
                "slot_key": "downloader_interstitial_gate",
                "defaults": {
                    "name": "Downloader 5s Interstitial Ad Gate",
                    "ad_type": AdType.INTERSTITIAL,
                    "platform": AdPlatform.BOTH,
                    "ad_network": AdNetwork.CUSTOM,
                    "script_code": INTERSTITIAL_HTML,
                    "click_url": "https://example.com",
                    "skip_after_seconds": 5,
                    "priority": 1,
                    "is_active": True,
                    "show_to_premium": False,
                },
            },
            {
                "slot_key": "web_top_banner",
                "defaults": {
                    "name": "Web Top Header Banner Ad",
                    "ad_type": AdType.BANNER,
                    "platform": AdPlatform.WEB,
                    "ad_network": AdNetwork.CUSTOM,
                    "script_code": TOP_BANNER_HTML,
                    "click_url": "https://example.com",
                    "priority": 1,
                    "is_active": True,
                    "show_to_premium": False,
                },
            },
            {
                "slot_key": "downloader_mid_banner",
                "defaults": {
                    "name": "Downloader Mid-Page Banner Ad",
                    "ad_type": AdType.BANNER,
                    "platform": AdPlatform.WEB,
                    "ad_network": AdNetwork.CUSTOM,
                    "script_code": MID_BANNER_HTML,
                    "click_url": "https://example.com",
                    "priority": 2,
                    "is_active": True,
                    "show_to_premium": False,
                },
            },
            {
                "slot_key": "web_bottom_banner",
                "defaults": {
                    "name": "Web Bottom Footer Banner Ad",
                    "ad_type": AdType.BANNER,
                    "platform": AdPlatform.WEB,
                    "ad_network": AdNetwork.CUSTOM,
                    "script_code": BOTTOM_BANNER_HTML,
                    "click_url": "https://example.com",
                    "priority": 3,
                    "is_active": True,
                    "show_to_premium": False,
                },
            },
        ]

        for spec in ad_specs:
            obj, created = AdSlot.objects.update_or_create(
                slot_key=spec["slot_key"],
                defaults=spec["defaults"],
            )
            action = "Created" if created else "Updated"
            self.stdout.write(
                f"  [{action}] {obj.slot_key} ({obj.ad_type} / {obj.platform}) -> active={obj.is_active}"
            )

        self.stdout.write(
            self.style.SUCCESS(
                f"\nZynBox seed complete! Total active AdSlots: {AdSlot.objects.filter(is_active=True).count()}"
            )
        )
