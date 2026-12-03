from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import Account

# Register your models here.

@admin.register(Account)
class AccountAdmin(UserAdmin):
    list_display = (
        "username",
        "email",
        "display_name",
        "is_staff",
        "is_active",
    )

    fieldsets = UserAdmin.fieldsets + (
        (
            "StudioSlot Profile",
            {
                "fields": (
                    "display_name",
                    "bio",
                    "avatar",
                ),
            },
        ),
    )

    add_fieldsets = UserAdmin.add_fieldsets + (
        (
            "StudioSlot Profile",
            {
                "fields": (
                    "email",
                    "display_name",
                ),
            },
        ),
    )