from django.contrib import admin
from apps.audit.models import AuditLog

@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ("created_at", "actor_username", "action", "resource_type", "resource_id", "ip_address")
    list_filter = ("action", "resource_type")
    search_fields = ("actor_username", "resource_id")
    readonly_fields = ("id", "actor", "actor_username", "action", "resource_type", "resource_id", "details", "ip_address", "user_agent", "created_at")