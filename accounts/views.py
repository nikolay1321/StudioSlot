from django.shortcuts import render
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.views import LoginView
from django.urls import reverse_lazy
from django.views.generic import CreateView, DetailView, UpdateView, TemplateView
from .forms import AccountRegistrationForm, AccountProfileForm
from .models import Account
from reservations.models import Reservation
from studios.models import Studio

# Create your views here.

class RegisterView(CreateView):
    model = Account
    form_class = AccountRegistrationForm
    template_name = "accounts/register.html"
    success_url = reverse_lazy("accounts:login")

class AccountLoginView(LoginView):
    template_name = "registration/login.html"
    redirect_authenticated_user = True

class ProfileDetailView(LoginRequiredMixin, DetailView):
    model = Account
    template_name = "accounts/profile.html"

    def get_object(self, queryset=None):
        return self.request.user

class ProfileUpdateView(LoginRequiredMixin, UpdateView):
    model = Account
    form_class = AccountProfileForm
    template_name = "accounts/profile_form.html"
    success_url = reverse_lazy("accounts:profile")

    def get_object(self, queryset=None):
        return self.request.user

class DashboardView(LoginRequiredMixin, TemplateView):
    template_name = "accounts/dashboard.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        user = self.request.user

        context["is_host"] = user.has_perm(
            "studios.add_studio"
        )

        context["my_reservations"] = (
            Reservation.objects.filter(user=user)
            .select_related("studio")
            .order_by("-created_at")[:6]
        )

        if context["is_host"]:
            context["my_studios"] = (
                Studio.objects.filter(owner=user)
                .order_by("-created_at")[:6]
            )

            context["booking_requests"] = (
                Reservation.objects.filter(
                    studio__owner=user,
                    status=Reservation.Status.PENDING,
                )
                .select_related("studio", "user")
                .order_by("start_at")[:6]
            )
        return context