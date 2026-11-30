import uuid
from django.conf import settings
from django.db import models


class Notification(models.Model):
    class Type(models.TextChoices):
        DOCUMENT_NEW = "DOCUMENT_NEW", "Tài liệu mới"
        DOCUMENT_SHARED = "DOCUMENT_SHARED", "Được chia sẻ tài liệu"
        COMMENT_ADDED = "COMMENT_ADDED", "Bình luận mới"
        COMMENT_REPLY = "COMMENT_REPLY", "Trả lời bình luận"
        SYSTEM = "SYSTEM", "Hệ thống"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="notifications"
    )
    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="+"
    )
    type = models.CharField(max_length=30, choices=Type.choices, db_index=True)
    title = models.CharField(max_length=255)
    message = models.TextField()
    document = models.ForeignKey(
        "documents.Document", on_delete=models.CASCADE, null=True, blank=True
    )
    is_read = models.BooleanField(default=False, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        db_table = "notifications"
        ordering = ["-created_at"]


class NotificationPreference(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="notification_preference"
    )
    in_app_new_document = models.BooleanField(default=True)
    in_app_shared = models.BooleanField(default=True)
    in_app_comment = models.BooleanField(default=True)
    email_shared = models.BooleanField(default=True)
    email_comment = models.BooleanField(default=False)

    class Meta:
        db_table = "notification_preferences"