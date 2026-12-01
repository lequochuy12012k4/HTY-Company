from django.shortcuts import get_object_or_404
from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from core.pagination import StandardResultsPagination
from apps.notifications.models import Notification
from apps.notifications.serializers.notification_serializer import (
    NotificationSerializer,
    NotificationPreferenceSerializer,
)
from apps.notifications.services.notification_service import NotificationService


class NotificationListController(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        qs = Notification.objects.filter(recipient=request.user).select_related("actor", "document")
        if request.query_params.get("unread_only") == "true":
            qs = qs.filter(is_read=False)

        paginator = StandardResultsPagination()
        page_qs = paginator.paginate_queryset(qs, request, view=self)
        return paginator.get_paginated_response(NotificationSerializer(page_qs, many=True).data)


class NotificationUnreadCountController(APIView):
    permission_classes = [permissions.IsAuthenticated]
    throttle_classes = []
    def get(self, request):
        count = Notification.objects.filter(recipient=request.user, is_read=False).count()
        return Response({"unread_count": count})


class NotificationMarkReadController(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, pk):
        notif = get_object_or_404(Notification, id=pk, recipient=request.user)
        notif.is_read = True
        notif.save(update_fields=["is_read"])
        return Response({"message": "Đã đánh dấu đã đọc."})


class NotificationMarkAllReadController(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        updated = Notification.objects.filter(recipient=request.user, is_read=False).update(is_read=True)
        return Response({"message": f"Đã đánh dấu đã đọc {updated} thông báo."})


class NotificationPreferenceController(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        pref = NotificationService.get_or_create_preference(request.user)
        return Response(NotificationPreferenceSerializer(pref).data)

    def patch(self, request):
        pref = NotificationService.get_or_create_preference(request.user)
        serializer = NotificationPreferenceSerializer(pref, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)