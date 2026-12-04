from django.urls import path, include
from rest_framework.routers import DefaultRouter
from apps.audit.controllers.audit_controller import AuditLogController
from apps.audit.controllers.analytics_controller import AnalyticsController

router = DefaultRouter(trailing_slash=False)
router.register("audit-logs", AuditLogController, basename="audit-log")

urlpatterns = [
    path("admin/analytics", AnalyticsController.as_view(), name="admin-analytics"),
    path("", include(router.urls)),
]