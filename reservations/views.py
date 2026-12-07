from django.shortcuts import render
from .tasks import generate_equipment_checklist
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.db import transaction, models
from django.db.models import Q
from django.http import HttpResponseBadRequest
from django.shortcuts import redirect, get_object_or_404
from django.urls import reverse, reverse_lazy
from django.views import View
from django.views.generic import CreateView, UpdateView, ListView, DetailView, DeleteView

from studios.models import Studio
from .forms import ReservationEditForm, ReservationForm
from .models import Reservation

# Create your views here.

class ReservationListView(LoginRequiredMixin, ListView):
    model = Reservation
    template_name = "reservations/reservation_list.html"
    context_object_name = "reservation_list"

    def get_queryset(self):
        return (
            Reservation.objects.filter(
                Q(user=self.request.user)
                | Q(studio__owner=self.request.user)
            )
            .select_related("user", "studio", "studio__owner")
            .prefetch_related("requested_equipment")
            .distinct()
            .order_by("-created_at")
        )


class ReservationDetailView(LoginRequiredMixin, DetailView):
    model = Reservation
    template_name = "reservations/reservation_detail.html"

    def get_queryset(self):
        return (
            Reservation.objects.filter(
                Q(user=self.request.user)
                | Q(studio__owner=self.request.user)
            )
            .select_related("user", "studio", "studio__owner")
            .prefetch_related("requested_equipment")
        )


class ReservationCreateView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    CreateView,
):
    model = Reservation
    form_class = ReservationForm
    template_name = "reservations/reservation_form.html"
    permission_required = "reservations.add_reservation"

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["studio_id"] = self.request.GET.get("studio")
        return kwargs

    def form_valid(self, form):
        form.instance.user = self.request.user
        form.instance.status = Reservation.Status.PENDING

        return super().form_valid(form)

    def get_success_url(self):
        return reverse(
            "reservations:detail",
            kwargs={"pk": self.object.pk},
        )


class ReservationUpdateView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    UpdateView,
):
    model = Reservation
    form_class = ReservationEditForm
    template_name = "reservations/reservation_form.html"
    permission_required = "reservations.change_reservation"

    def get_queryset(self):
        return Reservation.objects.filter(
            user=self.request.user,
            status=Reservation.Status.PENDING,
        )

    def get_success_url(self):
        return reverse(
            "reservations:detail",
            kwargs={"pk": self.object.pk},
        )


class ReservationDeleteView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    DeleteView,
):
    model = Reservation
    template_name = "reservations/reservation_confirm_delete.html"
    permission_required = "reservations.delete_reservation"
    success_url = reverse_lazy("reservations:list")

    def get_queryset(self):
        return Reservation.objects.filter(
            user=self.request.user,
            status=Reservation.Status.PENDING,
        )


class ReservationDecisionView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    View,
):
    permission_required = "studios.change_studio"
    http_method_names = ["post"]

    def post(self, request, pk):
        action = request.POST.get("action")

        if action not in ("approve", "reject"):
            return HttpResponseBadRequest("Invalid action.")

        reservation = get_object_or_404(
            Reservation,
            pk=pk,
            studio__owner=request.user,
        )

        with transaction.atomic():
            Studio.objects.select_for_update().get(
                pk=reservation.studio_id
            )

            reservation = Reservation.objects.select_for_update().get(
                pk=reservation.pk
            )

            if reservation.status != Reservation.Status.PENDING:
                messages.error(
                    request,
                    "This reservation is no longer pending.",
                )

                return redirect(
                    "reservations:detail",
                    pk=reservation.pk,
                )

            if action == "approve":
                overlapping = Reservation.objects.filter(
                    studio=reservation.studio,
                    status=Reservation.Status.APPROVED,
                    start_at__lt=reservation.end_at,
                    end_at__gt=reservation.start_at,
                ).exclude(
                    pk=reservation.pk
                )

                if overlapping.exists():
                    messages.error(
                        request,
                        "This studio is already booked during that period.",
                    )

                    return redirect(
                        "reservations:detail",
                        pk=reservation.pk,
                    )

                reservation.status = Reservation.Status.APPROVED

                messages.success(
                    request,
                    "Reservation approved successfully.",
                )

            else:
                reservation.status = Reservation.Status.REJECTED

                messages.success(
                    request,
                    "Reservation rejected successfully.",
                )

            reservation.save(update_fields=["status"])

            if action == "approve":
                generate_equipment_checklist.delay_on_commit(
                    reservation.pk
                )

        return redirect(
            "reservations:detail",
            pk=reservation.pk,
        )

