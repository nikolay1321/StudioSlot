from django.shortcuts import render
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.shortcuts import get_object_or_404
from django.urls import reverse
from django.views.generic import CreateView, UpdateView, DeleteView
from studios.models import Studio
from .forms import ReviewForm
from .models import Review

# Create your views here.


class ReviewCreateView(
    LoginRequiredMixin,
    CreateView,
    PermissionRequiredMixin,
):
    model = Review
    form_class = ReviewForm
    template_name = "reviews/review_form.html"
    permission_required = "reviews.add_review"

    def get_studio(self):
        return get_object_or_404(Studio, pk=self.kwargs["studio_pk"])

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()

        kwargs["user"] = self.request.user
        kwargs["studio"] = self.get_studio()

        return kwargs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        context["studio"] = self.get_studio()

        return context

    def form_valid(self, form):
        form.instance.author = self.request.user
        form.instance.studio = self.get_studio()

        return super().form_valid(form)

    def get_success_url(self):
        return reverse("studios:detail", kwargs={"pk": self.object.studio_id})


class ReviewUpdateView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    UpdateView,
):
    model = Review
    form_class = ReviewForm
    template_name = "reviews/review_form.html"
    permission_required = "reviews.change_review"

    def get_queryset(self):
        return Review.objects.filter(
            author=self.request.user
        )

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()

        kwargs["user"] = self.request.user
        kwargs["studio"] = self.object.studio

        return kwargs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        context["studio"] = self.object.studio

        return context

    def get_success_url(self):
        return reverse("studios:detail", kwargs={"pk": self.object.studio_id})

class ReviewDeleteView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    DeleteView,
):
    model = Review
    template_name = "reviews/review_confirm_delete.html"
    permission_required = "reviews.delete_review"

    def get_queryset(self):
        return Review.objects.filter(
            author=self.request.user
        )

    def get_success_url(self):
        return reverse(
            "studios:detail",
            kwargs={"pk": self.object.studio_id},
        )