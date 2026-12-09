"""Admin registration for ZynBox Users."""
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .models import User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ("email", "username", "is_premium", "is_staff", "is_active", "date_joined")
    list_filter = ("is_premium", "is_staff", "is_active")
    search_fields = ("email", "username")
    ordering = ("-date_joined",)
    fieldsets = BaseUserAdmin.fieldsets + (
        (
            "ZynBox Preferences",
            {
                "fields": (
                    "avatar_url",
                    "preferred_quality",
                    "preferred_language",
                    "is_premium",
                )
            },
        ),
    )
