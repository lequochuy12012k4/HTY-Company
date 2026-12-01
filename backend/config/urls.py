from django.contrib import admin
from django.http import JsonResponse
from django.urls import include, path


def health_check(request):
    return JsonResponse({"status": "ok"})


urlpatterns = [
    path("api/health", health_check),
    path("admin/", admin.site.urls),
    path("api/", include("apps.users.routes")),
    path("api/", include("apps.documents.routes")),
    path("api/", include("apps.audit.routes")),
    path("api/", include("apps.notifications.routes")),
]