from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import User


@admin.register(User)
class FarmUserAdmin(UserAdmin):
    list_display = ("username", "full_name", "email", "role", "is_active", "last_login")
    list_filter = ("role", "is_active", "is_superuser")
    search_fields = ("username", "full_name", "email")
    ordering = ("full_name",)
    fieldsets = UserAdmin.fieldsets + (("Farm", {"fields": ("full_name", "role")}),)
    add_fieldsets = UserAdmin.add_fieldsets + (("Farm", {"fields": ("full_name", "role")}),)
