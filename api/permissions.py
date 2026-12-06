from rest_framework.permissions import (
    BasePermission,
    SAFE_METHODS,
)

from reservations.models import Reservation


class IsOwnerOrReadOnly(BasePermission):

    def has_object_permission(self, request, view, obj):

        if request.method in SAFE_METHODS:
            return True

        if not request.user.is_authenticated:
            return False

        owner_id = getattr(obj, "owner_id", None)

        if owner_id is None:
            owner_id = getattr(obj, "author_id", None)

        return owner_id == request.user.pk

class IsReservationParticipant(BasePermission):

    def has_permission(self, request, view):
        return request.user.is_authenticated

    def has_object_permission(self, request, view, obj):

        user = request.user

        is_booking_member = obj.user_id == user.pk

        is_studio_owner = (
            obj.studio.owner_id == user.pk
        )

        if request.method in SAFE_METHODS:
            return is_booking_member or is_studio_owner

        return (
            is_booking_member
            and obj.status == Reservation.Status.PENDING
        )
