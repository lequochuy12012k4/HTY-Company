import os
import uuid
from django.conf import settings
from django.db import models
from .author import Author
from .category import Category
from .tag import Tag

class Document(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True, default="")
    file = models.FileField(upload_to="documents/%Y/%m/")
    file_type = models.CharField(max_length=20, blank=True, default="")
    file_size = models.BigIntegerField(default=0)

    class Visibility(models.TextChoices):
        PUBLIC = "PUBLIC", "Công khai nội bộ"
        DEPARTMENT = "DEPARTMENT", "Nội bộ phòng"
        PRIVATE = "PRIVATE", "Riêng tư"

    author = models.ForeignKey(
        Author,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="documents",
    )
    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="documents",
    )
    tags = models.ManyToManyField(
        Tag,
        blank=True,
        related_name="documents",
    )
    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="uploaded_documents",
    )
    visibility = models.CharField(
        max_length=20,
        choices=Visibility.choices,
        default=Visibility.PUBLIC,
        db_index=True,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "documents"
        ordering = ["-created_at"]

    def save(self, *args, **kwargs):
        if self.file:
            _, ext = os.path.splitext(self.file.name)
            self.file_type = ext.lower().lstrip(".")
            try:
                self.file_size = self.file.size
            except Exception:
                pass
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title