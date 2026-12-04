import uuid
from django.conf import settings
from django.db import models
from django.db.models import Q
from .document import Document


class DocumentShare(models.Model):
    class Permission(models.TextChoices):
        VIEWER = "VIEWER", "Chỉ xem & tải"
        EDITOR = "EDITOR", "Chỉnh sửa"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    document = models.ForeignKey(Document, on_delete=models.CASCADE, related_name="shares")
    shared_with_user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="received_shares",
    )
    shared_with_department = models.CharField(max_length=100, blank=True, default="")
    permission = models.CharField(
        max_length=20,
        choices=Permission.choices,
        default=Permission.VIEWER,
    )
    granted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="granted_shares",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "document_shares"
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["document", "shared_with_user"],
                condition=Q(shared_with_user__isnull=False),
                name="unique_share_per_user",
            ),
            models.UniqueConstraint(
                fields=["document", "shared_with_department"],
                condition=~Q(shared_with_department=""),
                name="unique_share_per_department",
            ),
        ]

    def __str__(self):
        target = self.shared_with_user.username if self.shared_with_user else self.shared_with_department
        return f"{self.document.title} -> {target} ({self.permission})"