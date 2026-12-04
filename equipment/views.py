from django.shortcuts import render
from django.contrib.auth.mixins import(
    LoginRequiredMixin,
    PermissionRequiredMixin,
)
from django.db.models import Q
from django.urls import reverse, reverse_lazy
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from .forms import EquipmentForm, EquipmentEditForm, EquipmentCategoryForm
from .models import Equipment, EquipmentCategory
# Create your views here.

class EquipmentCategoryListView(ListView):
    model = EquipmentCategory
    template_name = "equipment/category_list.html"

class EquipmentCategoryCreateView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    CreateView,
):
    model = EquipmentCategory
    form_class = EquipmentCategoryForm
    template_name = "equipment/category_form.html"
    permission_required = "equipment.add_equipmentcategory"
    success_url = reverse_lazy("equipment:category_list")

class EquipmentListView(ListView):
    model = Equipment
    template_name = "equipment/equipment_list.html"
    context_object_name = "equipment_list"
    paginate_by = 12

    def get_queryset(self):
        queryset = Equipment.objects.filter(
            is_available=True
        ).select_related(
            "category",
            "owner",
        )

        search_query = self.request.GET.get("q", "").strip()
        category_id = self.request.GET.get("category", "")
        sort = self.request.GET.get("sort", "newest")

        if search_query:
            queryset = queryset.filter(
                Q(name__icontains=search_query) | Q(category__name__icontains=search_query)
            )

        if category_id.isdigit():
            queryset = queryset.filter(
                category_id=int(category_id)
            )

        sorting_options = {
            "newest": "-created_at",
            "price_asc": "daily_rate",
            "price_desc": "-daily_rate",
        }

        ordering = sorting_options.get(sort, "-created_at",)

        return queryset.order_by(ordering)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        context["categories"] = EquipmentCategory.objects.all()

        return context

class EquipmentDetailView(DetailView):
    model = Equipment
    template_name = "equipment/equipment_detail.html"

    def get_queryset(self):
        queryset = Equipment.objects.select_related("category", "owner",)

        if self.request.user.is_authenticated:
            return queryset.filter(
                Q(is_available=True)
                | Q(owner=self.request.user)
            )
        return queryset.filter(is_available=True)

class EquipmentCreateView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    CreateView,
):
    model = Equipment
    form_class = EquipmentForm
    template_name = "equipment/equipment_form.html"
    permission_required = "equipment.add_equipment"

    def form_valid(self, form):
        form.instance.owner = self.request.user

        return super().form_valid(form)

    def get_success_url(self):
        return reverse(
            "equipment:detail",
            kwargs={"pk": self.object.pk},
        )


class EquipmentUpdateView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    UpdateView,
):
    model = Equipment
    form_class = EquipmentForm
    template_name = "equipment/equipment_form.html"
    permission_required = "equipment.change_equipment"

    def get_queryset(self):
        return Equipment.objects.filter(
            owner=self.request.user
        )

    def get_success_url(self):
        return reverse(
            "equipment:detail",
            kwargs={"pk": self.object.pk},
        )

class EquipmentDeleteView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    DeleteView,
):
    model = Equipment
    template_name = "equipment/equipment_confirm_delete.html"
    permission_required = "equipment.delete_equipment"
    success_url = reverse_lazy("equipment:list")

    def get_queryset(self):
        return Equipment.objects.filter(
            owner=self.request.user
        )