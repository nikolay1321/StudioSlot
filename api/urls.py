from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import EquipmentViewSet, ReviewViewSet, StudioViewSet, ReservationViewSet

app_name = "api"

router = DefaultRouter()

router.register(
    "equipment",
    EquipmentViewSet,
    basename="equipment",
)

router.register(
    "studios",
    StudioViewSet,
    basename="studios",
)

router.register(
    "reservations",
    ReservationViewSet,
    basename="reservations",
)

router.register(
    "reviews",
    ReviewViewSet,
    basename="reviews",
)

urlpatterns = [
    path("", include(router.urls)),
]