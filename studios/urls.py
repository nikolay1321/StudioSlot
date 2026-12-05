from django.urls import path
from .views import(
    StudioListView,
    StudioDetailView,
    StudioCreateView,
    StudioUpdateView,
    StudioDeleteView,
)

app_name = "studios"

urlpatterns = [
    path("", StudioListView.as_view(), name="list"),
    path("add/", StudioCreateView.as_view(), name="add"),
    path("<int:pk>/", StudioDetailView.as_view(), name="detail"),
    path("<int:pk>/edit/", StudioUpdateView.as_view(), name="edit"),
    path("<int:pk>/delete/", StudioDeleteView.as_view(), name="delete"),
]