from django.utils.dateparse import parse_date
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import viewsets

from apps.audit.models import AuditLog
from apps.audit.serializers.audit_serializer import AuditLogSerializer
from apps.users.permissions.role_permissions import IsAdminRole


@extend_schema(tags=["Admin & Audit"])
class AuditLogController(viewsets.ReadOnlyModelViewSet):
    serializer_class = AuditLogSerializer
    permission_classes = [IsAdminRole]

    @extend_schema(
        parameters=[
            OpenApiParameter("action", OpenApiTypes.STR, required=False),
            OpenApiParameter("resource_type", OpenApiTypes.STR, required=False),
            OpenApiParameter("username", OpenApiTypes.STR, required=False),
            OpenApiParameter("ip_address", OpenApiTypes.STR, required=False),
            OpenApiParameter("created_from", OpenApiTypes.DATE, required=False),
            OpenApiParameter("created_to", OpenApiTypes.DATE, required=False),
        ]
    )
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)

    def get_queryset(self):
        qs = AuditLog.objects.select_related("actor").all()
        params = self.request.query_params

        if params.get("action"):
            qs = qs.filter(action=params["action"])
        if params.get("resource_type"):
            qs = qs.filter(resource_type=params["resource_type"])
        if params.get("username"):
            qs = qs.filter(actor_username__icontains=params["username"])
        if params.get("ip_address"):
            qs = qs.filter(ip_address=params["ip_address"])
        if params.get("created_from"):
            d_from = parse_date(params["created_from"])
            if d_from:
                qs = qs.filter(created_at__date__gte=d_from)
        if params.get("created_to"):
            d_to = parse_date(params["created_to"])
            if d_to:
                qs = qs.filter(created_at__date__lte=d_to)

        return qs