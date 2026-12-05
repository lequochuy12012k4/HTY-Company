import os
import re
import uuid
from django.conf import settings
from django.db import models
from django.utils import timezone
from django.utils.text import slugify
from .author import Author
from .category import Category
from .tag import Tag


def safe_document_upload_path(instance, filename: str) -> str:
    """Chuyển tên file tiếng Việt sang ASCII an toàn cho Supabase S3"""
    now = timezone.now()
    stem, ext = os.path.splitext(filename)
    stem_ascii = stem.replace("đ", "d").replace("Đ", "D")
    safe_stem = slugify(stem_ascii) or "document"
    safe_ext = re.sub(r"[^a-z0-9.]", "", ext.lower())
    short_uid = uuid.uuid4().hex[:8]
    return f"documents/{now:%Y/%m}/{short_uid}_{safe_stem[:80]}{safe_ext}"


class Document(models.Model):
    class Visibility(models.TextChoices):
        PUBLIC = "PUBLIC", "Công khai nội bộ"
        DEPARTMENT = "DEPARTMENT", "Nội bộ phòng"
        PRIVATE = "PRIVATE", "Riêng tư"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True, default="")
    file = models.FileField(upload_to=safe_document_upload_path)
    file_type = models.CharField(max_length=20, blank=True, default="")
    file_size = models.BigIntegerField(default=0)
<<<<<<< HEAD
    version = models.PositiveIntegerField(default=1)
=======
>>>>>>> 99a77c74e4478105641fba12c0493fff686637f9
    visibility = models.CharField(
        max_length=20,
        choices=Visibility.choices,
        default=Visibility.PUBLIC,
        db_index=True,
    )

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
<<<<<<< HEAD
    created_at = models.DateTimeField(auto_now_add=True,db_index=True)
    updated_at = models.DateTimeField(auto_now=True,db_index=True)
=======
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
>>>>>>> 99a77c74e4478105641fba12c0493fff686637f9

    class Meta:
        db_table = "documents"
        ordering = ["-created_at"]
<<<<<<< HEAD
        indexes = [
            models.Index(fields=["-created_at"], name="idx_doc_created_desc"),
            models.Index(fields=["visibility", "-created_at"], name="idx_doc_vis_created"),
        ]
=======
>>>>>>> 99a77c74e4478105641fba12c0493fff686637f9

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