from django.urls import path, include
from rest_framework.routers import DefaultRouter
from apps.audit.controllers.audit_controller import AuditLogController

router = DefaultRouter(trailing_slash=False)
router.register("audit-logs", AuditLogController, basename="audit-log")

urlpatterns = [
    path("", include(router.urls)),
]