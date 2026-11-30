from rest_framework import serializers
from apps.notifications.models import Notification, NotificationPreference


class NotificationSerializer(serializers.ModelSerializer):
    actor_username = serializers.CharField(source="actor.username", read_only=True)
    actor_full_name = serializers.CharField(source="actor.full_name", read_only=True)
    document_title = serializers.CharField(source="document.title", read_only=True)

    class Meta:
        model = Notification
        fields = (
            "id", "type", "title", "message", "document", "document_title",
            "actor", "actor_username", "actor_full_name", "is_read", "created_at",
        )


class NotificationPreferenceSerializer(serializers.ModelSerializer):
    class Meta:
        model = NotificationPreference
        fields = (
            "in_app_new_document",
            "in_app_shared",
            "in_app_comment",
            "email_shared",
            "email_comment",
        )