from rest_framework import viewsets
from apps.audit.models import AuditLog
from apps.audit.serializers.audit_serializer import AuditLogSerializer
from apps.users.permissions.role_permissions import IsAdminRole


class AuditLogController(viewsets.ReadOnlyModelViewSet):
    serializer_class = AuditLogSerializer
    permission_classes = [IsAdminRole]

    def get_queryset(self):
        qs = AuditLog.objects.select_related("actor").all()
        params = self.request.query_params
        if params.get("action"):
            qs = qs.filter(action=params["action"])
        if params.get("resource_type"):
            qs = qs.filter(resource_type=params["resource_type"])
        if params.get("username"):
            qs = qs.filter(actor_username__icontains=params["username"])
        return qs