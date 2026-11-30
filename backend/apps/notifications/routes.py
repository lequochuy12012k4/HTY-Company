from django.urls import path

from apps.notifications.controllers.notification_controller import (
    NotificationListController,
    NotificationUnreadCountController,
    NotificationMarkReadController,
    NotificationMarkAllReadController,
    NotificationPreferenceController,
)

urlpatterns = [
    path("notifications", NotificationListController.as_view(), name="notification-list"),
    path("notifications/unread-count", NotificationUnreadCountController.as_view(), name="notification-unread"),
    path("notifications/read-all", NotificationMarkAllReadController.as_view(), name="notification-read-all"),
    path("notifications/preferences", NotificationPreferenceController.as_view(), name="notification-preferences"),
    path("notifications/<uuid:pk>/read", NotificationMarkReadController.as_view(), name="notification-read"),
]