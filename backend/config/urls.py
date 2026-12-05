from django.contrib import admin
from django.http import JsonResponse
from django.urls import include, path
from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularRedocView,
    SpectacularSwaggerView,
)

from core.health import health_live, health_ready

urlpatterns = [
    path("api/health", health_live),
    path("api/health/ready", health_ready),
    path("admin/", admin.site.urls),

    # Swagger / OpenAPI 3
    path("api/schema", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"),
    path("api/redoc", SpectacularRedocView.as_view(url_name="schema"), name="redoc"),

    # API Modules
    path("api/", include("apps.users.routes")),
    path("api/", include("apps.documents.routes")),
    path("api/", include("apps.audit.routes")),
    path("api/", include("apps.notifications.routes")),
]