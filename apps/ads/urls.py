"""URL routes for the Ad Management System."""
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import ActiveAdsListView, AdConfigView, AdSlotManageViewSet, AdTrackEventView

router = DefaultRouter()
router.register(r"manage", AdSlotManageViewSet, basename="manage-ad-slot")

urlpatterns = [
    path("", ActiveAdsListView.as_view(), name="ads-active-list"),
    path("config/", AdConfigView.as_view(), name="ads-client-config"),
    path("<int:pk>/track/", AdTrackEventView.as_view(), name="ads-track-event"),
    path("", include(router.urls)),
]
