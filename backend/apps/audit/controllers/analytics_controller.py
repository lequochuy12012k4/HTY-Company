from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework.response import Response
from rest_framework.views import APIView
<<<<<<< HEAD

from core.cache import CacheService
=======
>>>>>>> 99a77c74e4478105641fba12c0493fff686637f9
from apps.audit.services.analytics_service import AnalyticsService
from apps.users.permissions.role_permissions import IsAdminRole


class AnalyticsController(APIView):
    permission_classes = [IsAdminRole]

    @extend_schema(
        tags=["Admin & Audit"],
        parameters=[OpenApiParameter("days", OpenApiTypes.INT, required=False, description="Mặc định 30 ngày")],
<<<<<<< HEAD
        responses={200: OpenApiTypes.OBJECT},
=======
        responses={200: dict},
>>>>>>> 99a77c74e4478105641fba12c0493fff686637f9
    )
    def get(self, request):
        try:
            days = min(365, max(1, int(request.query_params.get("days", 30))))
        except ValueError:
            days = 30
<<<<<<< HEAD

        cache_key = f"analytics:{days}"
        cached = CacheService.get(cache_key)
        if cached is not None:
            return Response(cached)

        data = AnalyticsService.get_dashboard_analytics(days=days)
        CacheService.set(cache_key, data, ttl=60)
        return Response(data)
=======
        return Response(AnalyticsService.get_dashboard_analytics(days=days))
>>>>>>> 99a77c74e4478105641fba12c0493fff686637f9
