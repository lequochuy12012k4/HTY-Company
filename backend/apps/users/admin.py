from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from apps.users.models import Department, Division, User


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ("username", "fullName", "email", "department", "division", "role", "is_active")
    list_filter = ("role", "department", "division", "is_active")
    fieldsets = UserAdmin.fieldsets + (
        ("Thông tin công ty", {"fields": ("fullName", "department", "division", "role")}),
    )


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ("name", "description", "created_at")


@admin.register(Division)
class DivisionAdmin(admin.ModelAdmin):
    list_display = ("name", "department", "created_at")
    list_filter = ("department",)