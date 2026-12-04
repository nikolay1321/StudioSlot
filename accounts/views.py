from django.shortcuts import render
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.views import LoginView
from django.urls import reverse_lazy
from django.views.generic import CreateView, DetailView, UpdateView
from .forms import AccountRegistrationForm, AccountProfileForm
from .models import Account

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