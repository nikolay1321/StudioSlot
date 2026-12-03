from django.contrib import admin
from .models import Studio

# Register your models here.

@admin.register(Studio)
class StudioAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "owner",
        "city",
        "hourly_rate",
        "capacity",
    )

    list_filter = ("city",)
    search_fields = ("name", "city", "owner__username")
    filter_horizontal = ("available_equipment",)