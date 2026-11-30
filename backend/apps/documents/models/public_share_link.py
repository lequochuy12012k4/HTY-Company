import secrets
import uuid
from django.conf import settings
from django.db import models
from .document import Document


def generate_share_token():
    return secrets.token_urlsafe(32)


class PublicShareLink(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    document = models.ForeignKey(Document, on_delete=models.CASCADE, related_name="public_links")
    token = models.CharField(max_length=64, unique=True, default=generate_share_token, db_index=True)
    password_hash = models.CharField(max_length=255, blank=True, default="")
    expires_at = models.DateTimeField()
    max_downloads = models.PositiveIntegerField(null=True, blank=True)
    download_count = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="created_share_links",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "public_share_links"
        ordering = ["-created_at"]

    def __str__(self):
        return f"PublicLink({self.document.title}) - active={self.is_active}"