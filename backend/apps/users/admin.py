from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from apps.users.models import User

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ("username", "fullName", "email", "department", "division", "role", "is_active")
    list_filter = ("role", "department", "division", "is_active")
    fieldsets = UserAdmin.fieldsets + (
        ("Thông tin công ty", {"fields": ("fullName", "department", "division", "role")}),
    )