"""Views for dynamic ad delivery, grouped client config, event tracking, and admin CRUD."""
from django.db.models import F
from django.shortcuts import get_object_or_404
from rest_framework import permissions, status, viewsets
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import AdSlot, AdType
from .serializers import (
    AdSlotManageSerializer,
    AdSlotPublicSerializer,
    AdTrackEventSerializer,
)


def _is_premium_request(request) -> bool:
    return bool(request.user and request.user.is_authenticated and getattr(request.user, "is_premium", False))


class ActiveAdsListView(APIView):
    """
    GET /api/ads/?platform=web|android&ad_type=banner|interstitial|preroll&slot_key=...
    Returns currently active, schedule-valid ad slots for the requesting client.
    """

    permission_classes = [permissions.AllowAny]

    def get(self, request):
        platform = request.query_params.get("platform")
        ad_type = request.query_params.get("ad_type") or request.query_params.get("placement")
        slot_key = request.query_params.get("slot_key")
        is_premium = _is_premium_request(request)

        qs = AdSlot.objects.for_client(platform=platform, is_premium=is_premium)
        if ad_type:
            qs = qs.filter(ad_type=ad_type)
        if slot_key:
            qs = qs.filter(slot_key=slot_key)

        serializer = AdSlotPublicSerializer(qs, many=True)
        response = Response(
            {
                "platform": platform or "all",
                "ads_enabled": len(serializer.data) > 0,
                "count": len(serializer.data),
                "ads": serializer.data,
            }
        )
        response["Cache-Control"] = "no-cache, no-store, must-revalidate"
        response["Pragma"] = "no-cache"
        return response


class AdConfigView(APIView):
    """
    GET /api/ads/config/?platform=web|android
    Returns active ads grouped by ad type (banner, interstitial, preroll) and slot_key.
    Ideal for initial app boot configuration on Android and Web.
    """

    permission_classes = [permissions.AllowAny]

    def get(self, request):
        platform = request.query_params.get("platform")
        is_premium = _is_premium_request(request)
        qs = AdSlot.objects.for_client(platform=platform, is_premium=is_premium)
        serialized = AdSlotPublicSerializer(qs, many=True).data

        grouped = {
            AdType.BANNER: [],
            AdType.INTERSTITIAL: [],
            AdType.PREROLL: [],
        }
        slots_by_key = {}
        for ad in serialized:
            grouped.setdefault(ad["ad_type"], []).append(ad)
            slots_by_key[ad["slot_key"]] = ad

        response = Response(
            {
                "platform": platform or "all",
                "is_premium_user": is_premium,
                "ads_enabled": len(serialized) > 0,
                "by_type": grouped,
                "by_slot_key": slots_by_key,
            }
        )
        response["Cache-Control"] = "no-cache, no-store, must-revalidate"
        response["Pragma"] = "no-cache"
        return response


class AdTrackEventView(APIView):
    """POST /api/ads/<id>/track/ - Atomically increment impression or click counter."""

    permission_classes = [permissions.AllowAny]

    def post(self, request, pk: int):
        serializer = AdTrackEventSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        event_type = serializer.validated_data["event_type"]

        ad_slot = get_object_or_404(AdSlot, pk=pk)
        if event_type == "impression":
            AdSlot.objects.filter(pk=ad_slot.pk).update(impressions_count=F("impressions_count") + 1)
        else:
            AdSlot.objects.filter(pk=ad_slot.pk).update(clicks_count=F("clicks_count") + 1)

        return Response(
            {"id": ad_slot.id, "slot_key": ad_slot.slot_key, "tracked": event_type},
            status=status.HTTP_200_OK,
        )


class AdSlotManageViewSet(viewsets.ModelViewSet):
    """Admin/staff CRUD endpoints for creating and updating AdSlots."""

    queryset = AdSlot.objects.all()
    serializer_class = AdSlotManageSerializer
    permission_classes = [permissions.IsAdminUser]
    filterset_fields = ["ad_type", "platform", "ad_network", "is_active", "show_to_premium"]
    search_fields = ["name", "slot_key", "ad_unit_id"]
    ordering_fields = ["priority", "impressions_count", "clicks_count", "updated_at"]
