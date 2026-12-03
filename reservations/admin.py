from django.contrib import admin

from .models import Reservation

# Register your models here.

@admin.register(Reservation)
class ReservationAdmin(admin.ModelAdmin):
    list_display = (
        "studio",
        "user",
        "start_at",
        "end_at",
        "status",
        "checklist_status",
    )

    list_filter = ("status", "checklist_status")
    search_fields = ("studio__name", "user__username")
    filter_horizontal = ("requested_equipment",)
