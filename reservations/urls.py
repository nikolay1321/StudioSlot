from django.urls import path
from .views import(
    ReservationDetailView,
    ReservationUpdateView,
    ReservationDeleteView,
    ReservationListView,
    ReservationCreateView,
    ReservationDecisionView,
)

app_name = "reservations"

urlpatterns = [
    path("", ReservationListView.as_view(), name="list"),
    path("add/", ReservationCreateView.as_view(), name="add"),
    path("<int:pk>/", ReservationDetailView.as_view(), name="detail"),
    path("<int:pk>/edit/", ReservationUpdateView.as_view(), name="edit"),
    path("<int:pk>/delete/", ReservationDeleteView.as_view(), name="delete"),
    path("<int:pk>/decision/", ReservationDecisionView.as_view(), name="decision"),
]