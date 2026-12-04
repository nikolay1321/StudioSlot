from django.urls import path

from .views import (
    EquipmentListView,
    EquipmentDetailView,
    EquipmentCreateView,
    EquipmentUpdateView,
    EquipmentDeleteView,
    EquipmentCategoryListView,
    EquipmentCategoryCreateView,
)

app_name = "equipment"

urlpatterns = [
    path(
        "categories/",
        EquipmentCategoryListView.as_view(),
        name="category_list",
    ),
    path(
        "categories/add/",
        EquipmentCategoryCreateView.as_view(),
        name="category_add",
    ),
    path(
        "",
        EquipmentListView.as_view(),
        name="list",
    ),
    path(
        "add/",
        EquipmentCreateView.as_view(),
        name="add",
    ),
    path(
        "<int:pk>/",
        EquipmentDetailView.as_view(),
        name="detail",
    ),
    path(
        "<int:pk>/edit/",
        EquipmentUpdateView.as_view(),
        name="edit",
    ),
    path(
        "<int:pk>/delete/",
        EquipmentDeleteView.as_view(),
        name="delete",
    ),
]