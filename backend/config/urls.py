from django.contrib import admin
from django.http import JsonResponse
from django.urls import include, path
from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularRedocView,
    SpectacularSwaggerView,
)

from core.health import health_live, health_ready

def root_view(request):
    return JsonResponse({
        "name": "HTY Company API",
        "version": "v1",
        "status": "running",
        "docs": "/api/v1/docs",
    })

urlpatterns = [
    path("", root_view, name="api-root"),
    path("api/v1/health", health_live),
    path("api/v1/health/ready", health_ready),
    path("admin/", admin.site.urls),

    # Swagger / OpenAPI 3
    path("api/v1/schema", SpectacularAPIView.as_view(), name="schema"),
    path("api/v1/docs", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"),
    path("api/v1/redoc", SpectacularRedocView.as_view(url_name="schema"), name="redoc"),

    # API Modules
    path("api/v1/", include("apps.users.routes")),
    path("api/v1/", include("apps.documents.routes")),
    path("api/v1/", include("apps.audit.routes")),
    path("api/v1/", include("apps.notifications.routes")),
]