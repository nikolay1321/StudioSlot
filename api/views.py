from django.shortcuts import render
from django.db.models import Q
from django.utils import timezone
from rest_framework import permissions, viewsets
from rest_framework.exceptions import PermissionDenied, ValidationError
from equipment.models import Equipment
from studios.models import Studio
from reservations.models import Reservation
from reviews.models import Review
from .permissions import IsOwnerOrReadOnly, IsReservationParticipant
from .serializers import EquipmentSerializer, StudioSerializer, ReservationSerializer, ReviewSerializer

# Create your views here.

def require_model_permission(request, permission_name):
    if not request.user.has_perm(permission_name):
        raise PermissionDenied(
            "You do not have permission to perform this action."
        )

class EquipmentViewSet(viewsets.ModelViewSet):
    queryset = (
        Equipment.objects.select_related("owner", "category")
        .order_by("-pk")
    )
    serializer_class = EquipmentSerializer

    permission_classes = [
        permissions.IsAuthenticatedOrReadOnly,
        IsOwnerOrReadOnly,
    ]

    def perform_create(self, serializer):
        require_model_permission(self.request, "equipment.add_equipment")

        serializer.save(owner=self.request.user)

    def perform_update(self, serializer):
        require_model_permission(self.request, "equipment.change_equipment")

        serializer.save()

    def perform_destroy(self, instance):
        require_model_permission(self.request, "equipment.delete_equipment")

        instance.delete()


class StudioViewSet(viewsets.ModelViewSet):
    queryset = (
        Studio.objects.select_related("owner")
        .prefetch_related("available_equipment")
        .order_by("-pk")
    )
    serializer_class = StudioSerializer

    permission_classes = [
        permissions.IsAuthenticatedOrReadOnly,
        IsOwnerOrReadOnly,
    ]

    def perform_create(self, serializer):
        require_model_permission(
            self.request,
            "studios.add_studio",
        )

        serializer.save(owner=self.request.user)

    def perform_update(self, serializer):
        require_model_permission(
            self.request,
            "studios.change_studio",
        )

        serializer.save()

    def perform_destroy(self, instance):
        require_model_permission(self.request, "studios.delete_studio")

        instance.delete()


class ReservationViewSet(viewsets.ModelViewSet):
    serializer_class = ReservationSerializer

    permission_classes = [
        IsReservationParticipant,
    ]

    def get_queryset(self):
        user = self.request.user

        if not user.is_authenticated:
            return Reservation.objects.none()

        return (
            Reservation.objects.filter(
                Q(user=user) | Q(studio__owner=user)
            )
            .select_related("user", "studio", "studio__owner")
            .prefetch_related("requested_equipment")
            .distinct()
            .order_by("-created_at")
        )

    def validate_booking(self, data, instance=None):
        studio = data.get(
            "studio",
            instance.studio if instance else None,
        )

        start_at = data.get(
            "start_at",
            instance.start_at if instance else None,
        )

        end_at = data.get(
            "end_at",
            instance.end_at if instance else None,
        )

        if studio is None or start_at is None or end_at is None:
            raise ValidationError("Studio, start time, and end time are required.")

        if instance and studio.pk != instance.studio_id:
            raise ValidationError({
                "studio": "You cannot change the studio."
            })

        if start_at <= timezone.now():
            raise ValidationError({
                "start_at": "The start time must be in the future."
            })

        if end_at <= start_at:
            raise ValidationError({
                "end_at": "End time must be after start time."
            })

        requested_equipment = data.get("requested_equipment")

        if requested_equipment is not None:
            allowed_ids = set(
                studio.available_equipment.filter(
                    owner=studio.owner,
                    is_available=True,
                ).values_list("pk", flat=True)
            )

            for item in requested_equipment:
                if item.pk not in allowed_ids:
                    raise ValidationError({
                        "requested_equipment": "Select only equipment available at this studio."
                    })

        overlapping = Reservation.objects.filter(
            studio=studio,
            status=Reservation.Status.APPROVED,
            start_at__lt=end_at,
            end_at__gt=start_at,
        )

        if instance:
            overlapping = overlapping.exclude(pk=instance.pk)

        if overlapping.exists():
            raise ValidationError({
                "start_at" : "This studio is already booked during that period."
            })

    def perform_create(self, serializer):
        require_model_permission(self.request, "reservations.add_reservation")

        self.validate_booking(serializer.validated_data)

        serializer.save(
            user=self.request.user,
            status=Reservation.Status.PENDING,
        )

    def perform_update(self, serializer):
        require_model_permission(self.request, "reservations.change_reservation")

        self.validate_booking(serializer.validated_data, instance=serializer.instance)

        serializer.save()

    def perform_destroy(self, instance):
        require_model_permission(self.request, "reservations.delete_reservation")

        instance.delete()

class ReviewViewSet(viewsets.ModelViewSet):
    queryset = (
        Review.objects.select_related("author", "studio")
        .order_by("-pk")
    )
    serializer_class = ReviewSerializer

    permission_classes = [
        permissions.IsAuthenticatedOrReadOnly,
        IsOwnerOrReadOnly,
    ]

    def perform_create(self, serializer):
        require_model_permission(self.request, "reviews.add_review")

        serializer.save(author=self.request.user)

    def perform_update(self, serializer):
        require_model_permission(self.request, "reviews.change_review")

        serializer.save()

    def perform_destroy(self, instance):
        require_model_permission(
            self.request,
            "reviews.delete_review",
        )

        instance.delete()
