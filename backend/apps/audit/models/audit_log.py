import uuid
from django.conf import settings
from django.db import models


class AuditLog(models.Model):
    class Action(models.TextChoices):
        REGISTER = "REGISTER", "Đăng ký"
        LOGIN = "LOGIN", "Đăng nhập"
        LOGIN_FAILED = "LOGIN_FAILED", "Đăng nhập thất bại"
        LOGOUT = "LOGOUT", "Đăng xuất"
        CREATE = "CREATE", "Tạo mới"
        UPDATE = "UPDATE", "Cập nhật"
        DELETE = "DELETE", "Xóa"
        FAVORITE = "FAVORITE", "Thay đổi yêu thích"
        DOWNLOAD = "DOWNLOAD", "Tải xuống"
        SHARE = "SHARE", "Chia sẻ tài liệu"
        COMMENT = "COMMENT", "Bình luận"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="audit_logs",
    )
    actor_username = models.CharField(max_length=150, blank=True, default="")
    action = models.CharField(max_length=30, choices=Action.choices, db_index=True)
    resource_type = models.CharField(max_length=50, db_index=True)
    resource_id = models.CharField(max_length=64, blank=True, default="")
    details = models.JSONField(default=dict, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.CharField(max_length=255, blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        db_table = "audit_logs"
        ordering = ["-created_at"]
<<<<<<< HEAD
        indexes = [
            models.Index(fields=["actor_username", "-created_at"], name="idx_audit_actor_created"),
        ]
=======
>>>>>>> 99a77c74e4478105641fba12c0493fff686637f9

    def __str__(self):
        return f"[{self.action}] {self.actor_username} -> {self.resource_type} ({self.resource_id})"