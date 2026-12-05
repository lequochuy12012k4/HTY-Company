import os
from rest_framework import serializers
from django.db.models import Q
from core.validators import validate_document_file
from apps.documents.models import Document, Favorite, Tag, DocumentShare
from .author_serializer import AuthorSerializer
from apps.documents.permissions.document_permissions import is_document_owner_or_manager

class DocumentSerializer(serializers.ModelSerializer):
    author_detail = AuthorSerializer(source="author", read_only=True)
    category_detail = serializers.SerializerMethodField()
    tags = serializers.PrimaryKeyRelatedField(
        many=True, queryset=Tag.objects.all(), required=False
    )
    tags_detail = serializers.SerializerMethodField()
    uploaded_by_username = serializers.CharField(source="uploaded_by.username", read_only=True)
    uploaded_by_department = serializers.CharField(source="uploaded_by.department", read_only=True)
    is_favorited = serializers.SerializerMethodField()
    file_name = serializers.SerializerMethodField()
    download_url = serializers.SerializerMethodField()
    visibility_display = serializers.CharField(source="get_visibility_display", read_only=True)
    my_permission = serializers.SerializerMethodField()

    class Meta:
        model = Document
        fields = (
            "id", "title", "description", "file", "file_name", "download_url",
            "file_type", "file_size", "author", "author_detail",
            "category", "category_detail", "tags", "tags_detail",
            "uploaded_by", "uploaded_by_username", "uploaded_by_department",
<<<<<<< HEAD
            "is_favorited", "created_at", "updated_at","visibility", "visibility_display", "my_permission","version"
        )
        read_only_fields = ("id", "file_type", "file_size", "uploaded_by", "created_at", "updated_at","version")
=======
            "is_favorited", "created_at", "updated_at","visibility", "visibility_display", "my_permission"
        )
        read_only_fields = ("id", "file_type", "file_size", "uploaded_by", "created_at", "updated_at")
>>>>>>> 99a77c74e4478105641fba12c0493fff686637f9
        extra_kwargs = {"file": {"write_only": True}}

    def validate_file(self, value):
        return validate_document_file(value)

    def get_category_detail(self, obj) -> dict | None:
        if not obj.category:
            return None
        return {"id": str(obj.category.id), "name": obj.category.name, "slug": obj.category.slug}

    def get_tags_detail(self, obj) -> list[dict]:
        return [{"id": str(t.id), "name": t.name, "slug": t.slug} for t in obj.tags.all()]

    def get_file_name(self, obj) -> str:
        return os.path.basename(obj.file.name) if obj.file else ""

    def get_download_url(self, obj) -> str:
        request = self.context.get("request")
        path = f"/api/documents/{obj.id}/download"
        return request.build_absolute_uri(path) if request else path

    def get_is_favorited(self, obj) -> bool:
        if hasattr(obj, "is_favorited_annotated"):
            return obj.is_favorited_annotated
        request = self.context.get("request")
        if request and request.user.is_authenticated:
            return Favorite.objects.filter(user=request.user, document=obj).exists()
        return False
    
    def get_my_permission(self, obj) -> str | None:
        request = self.context.get("request")
        if not (request and request.user.is_authenticated):
            return None
        user = request.user
        if is_document_owner_or_manager(user, obj):
            return "OWNER"
<<<<<<< HEAD
        if hasattr(obj, "has_editor_share_annotated"):
            return "EDITOR" if obj.has_editor_share_annotated else "VIEWER"

=======
>>>>>>> 99a77c74e4478105641fba12c0493fff686637f9
        q = Q(shared_with_user=user)
        if user.department:
            q |= Q(shared_with_department=user.department)
        if DocumentShare.objects.filter(
            document=obj, permission=DocumentShare.Permission.EDITOR
        ).filter(q).exists():
            return "EDITOR"
        return "VIEWER"