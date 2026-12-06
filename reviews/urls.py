from django.urls import path
from .views import (
    ReviewCreateView,
    ReviewUpdateView,
    ReviewDeleteView,
)

app_name = "reviews"

urlpatterns = [
    path(
        "studio/<int:studio_pk>/add/",
        ReviewCreateView.as_view(),
        name="add",
    ),

    path(
        "<int:pk>/edit/",
        ReviewUpdateView.as_view(),
        name="edit",
    ),

    path(
        "<int:pk>/delete/",
        ReviewDeleteView.as_view(),
        name="delete",
    ),
]