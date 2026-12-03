from django.contrib import admin
from .models import EquipmentCategory, Equipment

# Register your models here.

@admin.register(EquipmentCategory)
class EquipmentCategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug")
    search_fields = ("name",)
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Equipment)
class EquipmentAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "owner",
        "category",
        "daily_rate",
        "is_available",
    )

    list_filter = ("category", "is_available")
    search_fields = ("name", "owner__username")
