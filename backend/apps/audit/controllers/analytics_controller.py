from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework.response import Response
from rest_framework.views import APIView
from apps.audit.services.analytics_service import AnalyticsService
from apps.users.permissions.role_permissions import IsAdminRole


class AnalyticsController(APIView):
    permission_classes = [IsAdminRole]

    @extend_schema(
        tags=["Admin & Audit"],
        parameters=[OpenApiParameter("days", OpenApiTypes.INT, required=False, description="Mặc định 30 ngày")],
        responses={200: dict},
    )
    def get(self, request):
        try:
            days = min(365, max(1, int(request.query_params.get("days", 30))))
        except ValueError:
            days = 30
        return Response(AnalyticsService.get_dashboard_analytics(days=days))