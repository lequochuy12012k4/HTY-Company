import uuid
from django.conf import settings
from django.db import models
from .document import Document


class Favorite(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="favorites",
    )
    document = models.ForeignKey(
        Document,
        on_delete=models.CASCADE,
        related_name="favorited_by",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "favorites"
        constraints = [
            models.UniqueConstraint(
                fields=["user", "document"],
                name="unique_user_document_favorite",
            )
        ]

    def __str__(self):
        return f"{self.user.username} - {self.document.title}"