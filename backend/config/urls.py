from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include("apps.users.routes")),
    path("api/", include("apps.documents.routes")),
    path("api/", include("apps.audit.routes")),
    path("api/", include("apps.notifications.routes"))
]