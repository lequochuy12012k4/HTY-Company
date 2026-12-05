from django.shortcuts import get_object_or_404
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import permissions
from rest_framework.response import Response
from rest_framework.views import APIView

<<<<<<< HEAD
from core.cache import CacheService
=======
>>>>>>> 99a77c74e4478105641fba12c0493fff686637f9
from core.pagination import StandardResultsPagination
from apps.notifications.models import Notification
from apps.notifications.serializers.notification_serializer import (
    NotificationPreferenceSerializer,
    NotificationSerializer,
)
from apps.notifications.services.notification_service import NotificationService


class NotificationListController(APIView):
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(
        tags=["Notifications"],
        parameters=[
            OpenApiParameter("unread_only", OpenApiTypes.BOOL, required=False),
            OpenApiParameter("page", OpenApiTypes.INT, required=False),
            OpenApiParameter("page_size", OpenApiTypes.INT, required=False),
        ],
        responses={200: NotificationSerializer(many=True)},
    )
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

<<<<<<< HEAD
    @extend_schema(tags=["Notifications"], responses={200: OpenApiTypes.OBJECT})
    def get(self, request):
        cache_key = f"unread:{request.user.id}"
        cached = CacheService.get(cache_key)
        if cached is not None:
            return Response({"unread_count": cached})

        count = Notification.objects.filter(recipient=request.user, is_read=False).count()
        CacheService.set(cache_key, count, ttl=300)
=======
    @extend_schema(tags=["Notifications"], responses={200: dict})
    def get(self, request):
        count = Notification.objects.filter(recipient=request.user, is_read=False).count()
>>>>>>> 99a77c74e4478105641fba12c0493fff686637f9
        return Response({"unread_count": count})


class NotificationMarkReadController(APIView):
    permission_classes = [permissions.IsAuthenticated]

<<<<<<< HEAD
    @extend_schema(tags=["Notifications"], request=None, responses={200: OpenApiTypes.OBJECT})
=======
    @extend_schema(tags=["Notifications"], request=None, responses={200: dict})
>>>>>>> 99a77c74e4478105641fba12c0493fff686637f9
    def post(self, request, pk):
        notif = get_object_or_404(Notification, id=pk, recipient=request.user)
        notif.is_read = True
        notif.save(update_fields=["is_read"])
<<<<<<< HEAD
        CacheService.delete(f"unread:{request.user.id}")
=======
>>>>>>> 99a77c74e4478105641fba12c0493fff686637f9
        return Response({"message": "Đã đánh dấu đã đọc."})


class NotificationMarkAllReadController(APIView):
    permission_classes = [permissions.IsAuthenticated]

<<<<<<< HEAD
    @extend_schema(tags=["Notifications"], request=None, responses={200: OpenApiTypes.OBJECT})
    def post(self, request):
        updated = Notification.objects.filter(recipient=request.user, is_read=False).update(is_read=True)
        CacheService.delete(f"unread:{request.user.id}")
=======
    @extend_schema(tags=["Notifications"], request=None, responses={200: dict})
    def post(self, request):
        updated = Notification.objects.filter(recipient=request.user, is_read=False).update(is_read=True)
>>>>>>> 99a77c74e4478105641fba12c0493fff686637f9
        return Response({"message": f"Đã đánh dấu đã đọc {updated} thông báo."})


class NotificationPreferenceController(APIView):
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(tags=["Notifications"], responses={200: NotificationPreferenceSerializer})
    def get(self, request):
        pref = NotificationService.get_or_create_preference(request.user)
        return Response(NotificationPreferenceSerializer(pref).data)

    @extend_schema(
        tags=["Notifications"],
        request=NotificationPreferenceSerializer,
        responses={200: NotificationPreferenceSerializer},
    )
    def patch(self, request):
        pref = NotificationService.get_or_create_preference(request.user)
        serializer = NotificationPreferenceSerializer(pref, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)