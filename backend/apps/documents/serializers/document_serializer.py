import os
from rest_framework import serializers
from core.validators import validate_document_file
from apps.documents.models import Document, Favorite
from .author_serializer import AuthorSerializer


class DocumentSerializer(serializers.ModelSerializer):
    author_detail = AuthorSerializer(source="author", read_only=True)
    uploaded_by_username = serializers.CharField(source="uploaded_by.username", read_only=True)
    uploaded_by_department = serializers.CharField(source="uploaded_by.department", read_only=True)
    is_favorited = serializers.SerializerMethodField()
    file_name = serializers.SerializerMethodField()
    download_url = serializers.SerializerMethodField()

    class Meta:
        model = Document
        fields = (
            "id", "title", "description", "file", "file_name", "download_url",
            "file_type", "file_size", "author", "author_detail",
            "uploaded_by", "uploaded_by_username", "uploaded_by_department",
            "is_favorited", "created_at", "updated_at",
        )
        read_only_fields = ("id", "file_type", "file_size", "uploaded_by", "created_at", "updated_at")
        extra_kwargs = {
            "file": {"write_only": True},
        }

    def validate_file(self, value):
        return validate_document_file(value)

    def get_file_name(self, obj):
        return os.path.basename(obj.file.name) if obj.file else ""

    def get_download_url(self, obj):
        request = self.context.get("request")
        path = f"/api/documents/{obj.id}/download"
        return request.build_absolute_uri(path) if request else path

    def get_is_favorited(self, obj):
        if hasattr(obj, "is_favorited_annotated"):
            return obj.is_favorited_annotated
        request = self.context.get("request")
        if request and request.user.is_authenticated:
            return Favorite.objects.filter(user=request.user, document=obj).exists()
        return False