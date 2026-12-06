from django.shortcuts import render
from decimal import Decimal, InvalidOperation
from django.contrib.auth.mixins import (
    LoginRequiredMixin,
    PermissionRequiredMixin,
)
from django.db.models import Q
from django.urls import reverse, reverse_lazy
from django.views.generic import (
    CreateView,
    DeleteView,
    DetailView,
    ListView,
    UpdateView,
)
from .forms import StudioForm, StudioEditForm
from .models import Studio
from reviews.models import Review

# Create your views here.

class StudioListView(ListView):
    model = Studio
    template_name = "studios/studio_list.html"
    context_object_name = "studio_list"
    paginate_by = 9

    def get_queryset(self):
        queryset = Studio.objects.select_related(
            "owner"
        ).prefetch_related(
            "available_equipment"
        )

        search_query = self.request.GET.get("q", "").strip()
        city = self.request.GET.get("city", "").strip()
        max_price = self.request.GET.get("max_price", "").strip()
        sort = self.request.GET.get("sort", "newest")

        if search_query:
            queryset = queryset.filter(
                Q(name__icontains=search_query)
                | Q(city__icontains=search_query)
                | Q(description__icontains=search_query)
            )
        if city:
            queryset = queryset.filter(
                city__iexact = city
            )

        if max_price:
            try:
                price = Decimal(max_price)

                if price >= 0:
                    queryset = queryset.filter(
                        hourly_rate__lte = price
                    )
            except InvalidOperation:
                pass

        sorting_options = {
            "newest": "-created_at",
            "price_asc": "hourly_rate",
            "price_desc": "-hourly_rate",
            "capacity": "-capacity",
        }

        ordering = sorting_options.get(
            sort,
            "-created_at",
        )

        return queryset.order_by(ordering)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        context["cities"] = (
            Studio.objects.order_by("city")
            .values_list("city", flat=True)
            .distinct()
        )

        return context

class StudioDetailView(DetailView):
    model = Studio
    template_name = "studios/studio_detail.html"

    def get_queryset(self):
        return Studio.objects.select_related(
            "owner"
        ).prefetch_related(
            "available_equipment",
            "reviews__author",
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        user = self.request.user
        user_review = None

        if user.is_authenticated:
            user_review = Review.objects.filter(
                studio=self.object,
                author=user,
            ).first()

        context["can_review"] = (
            user.is_authenticated
            and user.has_perm("reviews.add_review")
            and user != self.object.owner
            and user_review is None
        )

        return context


class StudioCreateView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    CreateView,
):
    model = Studio
    form_class = StudioForm
    template_name = "studios/studio_form.html"
    permission_required = "studios.add_studio"

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["user"] = self.request.user
        return kwargs

    def form_valid(self, form):
        form.instance.owner = self.request.user
        return super().form_valid(form)

    def get_success_url(self):
        return reverse(
            "studios:detail",
            kwargs={"pk": self.object.pk},
        )

class StudioUpdateView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    UpdateView,
):
    model = Studio
    form_class = StudioEditForm
    template_name = "studios/studio_form.html"
    permission_required = "studios.change_studio"

    def get_queryset(self):
        return Studio.objects.filter(
            owner = self.request.user
        )

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["user"] = self.request.user
        return kwargs

    def get_success_url(self):
        return reverse(
            "studios:detail",
            kwargs = {"pk": self.object.pk},
        )

class StudioDeleteView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    DeleteView,
):
    model = Studio
    template_name = "studios/studio_confirm_delete.html"
    permission_required = "studios.delete_studio"
    success_url = reverse_lazy("studios:list")

    def get_queryset(self):
        return Studio.objects.filter(
            owner = self.request.user
        )
